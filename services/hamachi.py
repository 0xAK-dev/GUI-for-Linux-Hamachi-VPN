import subprocess

class HamachiService:
    @staticmethod
    def create(name, password):
        try:
            result = subprocess.run(
                ["hamachi", "create", name, password],
                capture_output=True, text=True, timeout=5
            )
            if (
                result.returncode == 0
                and "failed" not in result.stdout.lower()
                and "error" not in result.stdout.lower()
            ):
                return {
                    'success': True,
                    'stdout': result.stdout,
                }
            return {
                    'success': False,
                    'stdout': result.stdout,
                    'stderr': result.stderr,
                }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Command execution timed out"
            }

    @staticmethod
    def delete(name):
        return subprocess.run(
            ["hamachi", "delete", name],
            capture_output=True, text=True, timeout=5
        )

    @staticmethod
    def join(name, password):
        return subprocess.run(
            ["hamachi", "do-join", name, password],
            capture_output=True, text=True, timeout=5
        )

    @staticmethod
    def leave(name):
        return subprocess.run(
            ["hamachi", "leave", name],
            capture_output=True, text=True, timeout=5
        )


