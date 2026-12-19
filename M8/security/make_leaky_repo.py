"""Build a small Git repo that makes the classic mistake: a key committed, then 'removed' in the next commit.
    python3 security/make_leaky_repo.py /tmp/leaky
Then: python3 security/secret_scan.py /tmp/leaky  (clean!)  and  ... --history  (found)."""
import subprocess
import sys
from pathlib import Path

FAKE = "sk-proj-" + "Zq8" * 8 + "Fk2Lm9Xw"            # course-made, not a real key


def make(path):
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    g = lambda *a: subprocess.run(["git", "-C", str(p), *a], check=True, capture_output=True)
    g("init", "-q")
    g("config", "user.email", "learner@example.com")
    g("config", "user.name", "Learner")
    (p / "app.py").write_text(f'OPENAI_API_KEY = "{FAKE}"\nprint("hello")\n')
    g("add", ".")
    g("commit", "-qm", "first version")
    (p / "app.py").write_text('import os\nOPENAI_API_KEY = os.environ["OPENAI_API_KEY"]\nprint("hello")\n')
    g("commit", "-qam", "move key to env (oops, still in history)")
    return p


if __name__ == "__main__":
    print("made", make(sys.argv[1] if len(sys.argv) > 1 else "/tmp/leaky"))
