import sys
from dulwich import porcelain

def push_with_token(token):
    url = f"https://{token}@github.com/NextGen-Thinkers/plantcare-reminderNEW.git"
    print(f"Pushing to {url[:25]}... with token")
    try:
        porcelain.push('.', url, 'refs/heads/main:refs/heads/main')
        print("Successfully pushed to GitHub!")
    except Exception as e:
        print("Push error:", e)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        token = sys.argv[1].strip()
        push_with_token(token)
    else:
        print("Usage: python push_to_github.py <GITHUB_PERSONAL_ACCESS_TOKEN>")
