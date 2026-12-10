import json
import tomllib

from pathlib import Path


class ProjectDetector:

    def detect(
        self,
        files: list[str],
        package_json: str = "",
        pyproject_toml: str = "",
        requirements_txt: str = "",
    ):

        file_set = set(files)

        result = {
            "language": "unknown",
            "framework": "unknown",
            "package_manager": "unknown",
            "manifest": None,
        }

        # Node.js detection
        if "package.json" in file_set:

            result["language"] = "javascript"

            package = json.loads(package_json) if package_json else {}

            dependencies = {
                **package.get("dependencies", {}),
                **package.get("devDependencies", {}),
            }

            if "next" in dependencies:
                result["framework"] = "nextjs"

            elif "express" in dependencies:
                result["framework"] = "express"

            elif "react" in dependencies:
                result["framework"] = "react"

            if "pnpm-lock.yaml" in file_set:
                result["package_manager"] = "pnpm"

            elif "yarn.lock" in file_set:
                result["package_manager"] = "yarn"

            elif "bun.lock" in file_set or "bun.lockb" in file_set:
                result["package_manager"] = "bun"

            else:
                result["package_manager"] = "npm"

            result["manifest"] = "package.json"

        # Python detection
        elif (
            "pyproject.toml" in file_set
            or "requirements.txt" in file_set
        ):

            result["language"] = "python"

            dependencies = []

            if pyproject_toml:
                config = tomllib.loads(pyproject_toml)

                project = config.get("project", {})

                dependencies.extend(project.get("dependencies", []))

                optional = project.get("optional-dependencies", {})

                for group in optional.values():
                    dependencies.extend(group)

                poetry = config.get("tool", {}).get("poetry", {})

                dependencies.extend(poetry.get("dependencies", {}).keys())

            if requirements_txt:
                dependencies.extend(requirements_txt.splitlines())

            dependency_text = " ".join(dependencies).lower()

            if "fastapi" in dependency_text:
                result["framework"] = "fastapi"

            elif "django" in dependency_text:
                result["framework"] = "django"

            elif "flask" in dependency_text:
                result["framework"] = "flask"

            if "uv.lock" in file_set:
                result["package_manager"] = "uv"

            elif "poetry.lock" in file_set:
                result["package_manager"] = "poetry"

            elif "Pipfile" in file_set:
                result["package_manager"] = "pipenv"

            else:
                result["package_manager"] = "pip"

            result["manifest"] = (
                "pyproject.toml"
                if "pyproject.toml" in file_set
                else "requirements.txt"
            )

        return result
