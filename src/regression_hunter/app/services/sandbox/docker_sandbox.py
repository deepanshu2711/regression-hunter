import docker
import re
import uuid
from urllib.parse import urlparse

class DockerSandbox:
    def __init__(self) -> None:
        self.client = docker.from_env()
        self.container = None
        self.workspace = "/workspace"

    def validate_repo_url(self, repo_url: str):
        parsed = urlparse(repo_url)
        if (
            parsed.scheme != "https"
            or parsed.hostname != "github.com"
            or parsed.username
            or parsed.password
            or parsed.port
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("Only HTTPS GitHub repositories are allowed")

        if not re.fullmatch(
            r"/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:\.git)?",
            parsed.path,
        ):
            raise ValueError("Invalid GitHub repository URL")

        return repo_url

    def validate_commit_sha(self, commit_sha: str):
        if not re.fullmatch(r"[a-fA-F0-9]{40}", commit_sha):
            raise ValueError("Invalid commit SHA")

    def create(self):
        self.container = self.client.containers.run(
            image="regression-hunter-node",
            command="sleep infinity",
            detach=True,
            name=f"regression-hunter-{uuid.uuid4().hex[:12]}",
            working_dir=self.workspace,
            mem_limit="512mb",
            nano_cpus=1_000_000_000,
            pids_limit=128,
            network_disabled=False,
            read_only=False,
            privileged=False,
            user="1000:1000",
            cap_drop=["ALL"],
            security_opt=["no-new-privileges:true"],
            tmpfs={
                "/workspace": "rw,exec,nosuid,nodev,size=1g,uid=1000,gid=1000",
                "/tmp":       "rw,exec,nosuid,nodev,size=512m,uid=1000,gid=1000",
            },
            labels={
                "app": "regression-hunter",
            },
        )
        return self.container.id
    
    def execute(self, command: list[str], workspace :str | None = None ):
        if not self.container:
           raise RuntimeError("Sandbox has not been created")
        # NOTE: exec_run() wait for the command to finish
        result = self.container.exec_run(
           cmd=command,
           workdir= workspace if workspace != None else self.workspace,
           demux=True
         )
        stdout, stderr = result.output
        return {
           "exit_code": result.exit_code,
           "stdout": stdout.decode(errors="replace") if isinstance(stdout, bytes) else "",
           "stderr": stderr.decode(errors="replace") if isinstance(stderr, bytes) else "",
        }

    def execute_detached(self,command:list[str]):
        if not self.container:
            raise RuntimeError("Sandbox has not been created")

        exec_instance = self.container.client.api.exec_create(
            container=self.container.id,
            cmd=command,
            workdir=self.workspace + "/repository",
            stderr=True,
            stdout=True
        )
        self.container.client.api.exec_start(exec_instance["Id"],detach=True)
        return exec_instance["Id"]

    def read_file(self, path: str):
        return self.execute(["cat", path])

    def clone_repo(self,repo_url:str):
        result = self.execute([
            "git",
            "clone",
            "--depth" , "1",
            repo_url,
            "repository"
        ])
        print("result of cloninig",result)
        if result["exit_code"] != 0:
            raise RuntimeError(result["stderr"])

        return result
    
    def checkout(self,commit_sha:str):
        result = self.execute([
            "git",
            "-C",
            "/workspace/repository",
            "fetch",
            "--depth=1",
            "origin",
            commit_sha,
        ])
        if result["exit_code"] != 0:
            raise RuntimeError(result["stderr"])

        result = self.execute([
            "git",
            "-C",
            "/workspace/repository",
            "checkout",
            "--detach",
            "FETCH_HEAD",
        ])
        if result["exit_code"] != 0:
            raise RuntimeError(result["stderr"])

        return result

    def inspect_repo(self):
        repo_path = "/workspace/repository"

        result = self.execute([
            "git",
            "-C",
            repo_path,
            "ls-tree",
            "-r",
            "--name-only",
            "HEAD",
        ]) 

        if result["exit_code"] != 0:
            raise RuntimeError(result["stderr"])

        files = result["stdout"].splitlines()

        def read_file(file_name):
            if file_name not in files:
                return ""
            output = self.execute([
                   "git",
                   "-C",
                   repo_path,
                   "show",
                   f"HEAD:{file_name}",
            ])

            if output["exit_code"] != 0:
                return ""
            return output["stdout"]
         
        return {
            "files": files,
            "package_json": read_file("package.json"),
            "pyproject_toml": read_file("pyproject.toml"),
            "requirements_txt": read_file("requirements.txt"),
        }

    def destroy(self):
        if self.container:
            try:
                self.container.remove(force=True)
            finally:
                self.container = None



