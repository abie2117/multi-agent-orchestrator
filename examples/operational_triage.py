from app.orchestration.engine import execute

if __name__=='__main__':
    result=execute('Review a delayed supplier delivery and prepare a recommended response.')
    print(result)
