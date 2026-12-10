class DependencyInstaller:

    def install(self, sandbox, project: dict):

        language = project["language"]
        package_manager = project["package_manager"]

        if language == "python":
            return self.install_python(
                sandbox,
                package_manager
            )

        elif language == "javascript":
            return self.install_javascript(
                sandbox,
                package_manager
            )

        raise ValueError(f"Unsupported language: {language}")

    def install_python(self, sandbox, package_manager):

        if package_manager == "uv":
            command = ["uv", "sync", "--frozen"]

        elif package_manager == "poetry":
            command = ["poetry", "install", "--no-interaction"]

        elif package_manager == "pip":
            command = [
                "pip",
                "install",
                "-r",
                "requirements.txt"
            ]

        else:
            raise ValueError(
                f"Unsupported Python package manager: {package_manager}"
            )

        return self.execute_installation(sandbox, command)

    def install_javascript(self, sandbox, package_manager):

        if package_manager == "npm":
            command = ["npm", "i"]

        elif package_manager == "yarn":
            command = ["yarn", "install", "--ignore-scripts"]

        elif package_manager == "pnpm":
            command = ["pnpm", "install", "--ignore-scripts"]

        elif package_manager == "bun":
            command = ["bun", "install", "--ignore-scripts"]

        else:
            raise ValueError(
                f"Unsupported JavaScript package manager: {package_manager}"
            )

        return self.execute_installation(sandbox, command)

    def execute_installation(self, sandbox, command):

        print(f"Installing dependencies: {command}")

        result = sandbox.execute(
            command,
            workspace="/workspace/repository"
        )

        if result["exit_code"] != 0:
            raise RuntimeError(
                f"Dependency installation failed:\n{result['stderr']}"
            )

        print("Dependencies installed successfully")

        return result
