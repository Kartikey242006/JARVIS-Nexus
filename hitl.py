import re
import functools

def human_approval(func):
    @functools.wraps(func)
    def wrapper(*args,**kwargs):

        command_details = f"Function: {func.__name__}\nArgs: {args}\nKwargs: {kwargs}"
        print("\n" + "="*40)
        print("[SECURITY GATEWAY] Pending Human Approval")
        print(f"Details:\n{command_details}")
        print("="*40)

        user_input = input("Do you approve this action? (y/n): ").strip().lower()
        if user_input == 'y':
            return func(*args, **kwargs)
        else:
            print("[SECURITY GATEWAY] Action Denied by User.")
        
            
    return wrapper


