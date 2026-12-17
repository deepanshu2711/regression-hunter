from sqlmodel import Session

from regression_hunter.app.db.engine import engine
from regression_hunter.app.models.error import ErrorEvent
from regression_hunter.app.services.sandbox.manager import SandboxManager
    
def process_error_event(error_id:int):
    print(f"processing error : {error_id}")

    with Session(engine) as session:
        error = session.get(ErrorEvent,error_id)
        if not error:
            print(f"error not found: {error_id}")
            return
        repo_url = error.repository_url
        commit_sha = error.base_sha
        exception_message = error.exception_message

    if not repo_url:
        raise ValueError("Repository URL is missing")

    if not commit_sha:
        raise ValueError("Base commit SHA is missing")

    print("Exception:", exception_message)
    print("Repository:", repo_url)
    print("Commit:", commit_sha)

    error_context = {
        "id": str(error.id),
        "repository_url": error.repository_url,
        "base_sha": error.base_sha,
        "exception_type": error.exception_type,
        "exception_message": error.exception_message,
        "stacktrace": error.stacktrace,
        "request_method": error.request_method,
        "request_path": error.request_path,
        "event_payload": error.event_payload,
    }

    print("request path:", error_context['request_path'])

    manager = SandboxManager()
    result = manager.analyze_repo(
        repo_url=repo_url,
        commit_sha=commit_sha,
        error_context=error_context
    )

    print("Repository analysis:", result)

        # TODO:
        # 1. Fetch repository information
        # 2. Clone GitHub repository
        # 3. Checkout the affected commit
        # 4. Reproduce the error
        # 5. Generate failing test
        # 6. Attempt AI fix
        # 7. Create draft PR

    print(f"Finished processing error: {error_id}")

    return result

