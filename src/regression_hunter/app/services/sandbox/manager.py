from regression_hunter.app.services.repository.dependency_installer import DependencyInstaller
from regression_hunter.app.services.reproduction.error_matcher import ErrorMatcher
from regression_hunter.app.services.reproduction.reproducer import Reproducer
from regression_hunter.app.services.reproduction.request_builder import RequestBuilder
from regression_hunter.app.services.runners.node_runner import NodeRunner
from regression_hunter.app.services.sandbox.docker_sandbox import DockerSandbox
from regression_hunter.app.services.repository.project_detector import ProjectDetector
from regression_hunter.app.services.testing.test_generator import TestGenerator
from regression_hunter.app.services.testing.test_runner import TestRunner
from regression_hunter.app.services.testing.test_validator import TestValidator


class SandboxManager:
    def analyze_repo(self,repo_url:str,commit_sha:str,error_context):
        sandbox = DockerSandbox() 
        try:
            sandbox.create()
            print("Sandbox Created")

            sandbox.clone_repo(repo_url)
            print("Repository Cloned")

            sandbox.checkout(commit_sha)
            print("Commit Checked Out")

            repository_data = sandbox.inspect_repo()
            detector = ProjectDetector()

            project = detector.detect(
                files=repository_data["files"],
                package_json=repository_data["package_json"],
                pyproject_toml=repository_data["pyproject_toml"],
                requirements_txt=repository_data["requirements_txt"],
            )

            print("Detected Project:", project)

            installer = DependencyInstaller()
            installation = installer.install(
                sandbox=sandbox,
                project=project,
            )
            print("Installation, completed")

            runner = NodeRunner(sandbox)
            runner.start()
            print("Runner Started Successfully")

            request_builder = RequestBuilder()
            request = request_builder.build(
                event_payload=error_context['event_payload'],
                request_method=error_context['request_method'],
                request_path=error_context['request_path']
            )
            print("Request Build Successfully")

            repoducer = Reproducer(sandbox)
            reproduced_error_result = repoducer.reproduce(request)
            print("Error Reproduced Successfully", reproduced_error_result)

            error_matcher = ErrorMatcher()
            error_matcher_result = error_matcher.match(
                expected_type=error_context['exception_type'], 
                expected_message=error_context['exception_message'],
                actual_output=reproduced_error_result['body']
            )
            print('Error Matcher Run Successfully:', error_matcher_result)

            generator = TestGenerator()
            generated = generator.generate(
                request=request,
                error_context=error_context,
                base_url="http://localhost:3000"
            )

            print("TestGenerator Run Successfully",generated.filename)
            print("Generated Source",generated.source)

            test_runner = TestRunner()
            test_result = test_runner.run(
                sandbox=sandbox,
                generated_test=generated,
                project_info=project
            )

            print("Passed:", test_result.passed)
            print("Exit code:", test_result.exit_code)
            print("Stdout:", test_result.stdout)
            print("Stderr:", test_result.stderr)

            validator = TestValidator()
            validation = validator.validate(
                test_result=test_result,
                error_match_result=error_matcher_result
            )
            print("Test Validation:", validation)

            #NOTE: Next PatchGenerator

            return {
                "status": "reproduced" if error_matcher_result['reproduced'] else "not_reproduced",
                "project":project,
                "reproduction": reproduced_error_result,
                "error_match": error_matcher_result,
            }

        finally:
            sandbox.destroy()
            print("Sandbox Destroyed")

