"""Filesystem command implementations: ls, cd, pwd, mkdir, rm, mv, touch, echo"""
import os, shutil, time
from commands import utils

def ls(args):
    """List directory contents. Usage: ls [path]", supports one optional path."""
    path = args[0] if args else os.getcwd()
    path = os.path.expanduser(path)
    try:
        entries = list(os.scandir(path))
    except Exception as e:
        print(f"ls: cannot access '{path}': {e}")
        return
    # Print simple long listing
    print(f"Listing: {path}")
    for ent in entries:
        try:
            typ = 'd' if ent.is_dir(follow_symlinks=False) else '-'
            size = utils.format_bytes(ent.stat(follow_symlinks=False).st_size)
            mtime = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ent.stat(follow_symlinks=False).st_mtime))
            print(f"{typ} {size:>9} {mtime} {ent.name}")
        except Exception:
            print(ent.name)

def cd(args):
    """Change current working directory. Usage: cd <dir>"""
    if not args:
        target = os.path.expanduser('~')
    else:
        target = os.path.expanduser(args[0])
    try:
        os.chdir(target)
    except Exception as e:
        print(f"cd: {e}")

def pwd(args):
    """Print working directory"""
    print(os.getcwd())

def mkdir(args):
    """Create directory. Usage: mkdir <dir>"""
    if not args:
        print('mkdir: missing operand')
        return
    path = os.path.expanduser(args[0])
    try:
        os.makedirs(path, exist_ok=False)
        print(f"Directory created: {path}")
    except FileExistsError:
        print(f"mkdir: cannot create directory '{path}': File exists")
    except Exception as e:
        print(f"mkdir: {e}")

def rm(args):
    """Remove file or directory. Usage: rm [-r] <path>"""
    if not args:
        print('rm: missing operand')
        return
    recursive = False
    # handle flag -r as first arg
    if args[0] == '-r':
        recursive = True
        args = args[1:]
        if not args:
            print('rm: missing operand')
            return
    target = os.path.expanduser(args[0])
    # safety checks (avoid deleting root or home accidentally)
    if target in ('/', os.path.expanduser('~')):
        print('rm: refusing to remove root or home directory')
        return
    if not os.path.exists(target):
        print(f"rm: cannot remove '{target}': No such file or directory")
        return
    try:
        if os.path.isdir(target) and not os.path.islink(target):
            if recursive:
                shutil.rmtree(target)
                print(f"Removed directory tree: {target}")
            else:
                os.rmdir(target)
                print(f"Removed directory: {target}")
        else:
            os.remove(target)
            print(f"Removed file: {target}")
    except Exception as e:
        print(f"rm: {e}")

def mv(args: list):
    """
    Moves or renames a file or directory.
    Usage: mv <source> <destination>
    """
    if len(args) != 2:
        print("Usage: mv <source> <destination>")
        return

    source, destination = args[0], args[1]
    
    # Check if the source exists
    if not os.path.exists(source):
        print(f"Error: Source '{source}' not found.")
        return

    try:
        shutil.move(source, destination)
        print(f"Moved '{source}' to '{destination}'.")
    except shutil.Error as e:
        print(f"Error: {e}")
    except FileNotFoundError:
        print(f"Error: Source '{source}' not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

def touch(args: list):
    """
    Create a new file or update the timestamp of an existing file.
    Usage: touch <filename>
    """
    if not args:
        print("Usage: touch <filename>")
        return
    
    file_path = args[0]
    
    try:
        # Open the file in append mode. This creates the file if it doesn't exist.
        with open(file_path, 'a'):
            os.utime(file_path, None)  # Update timestamp
        print(f"File created or timestamp updated: {file_path}")
    except Exception as e:
        print(f"touch: {e}")

def echo(args: list):
    """
    Writes text to a file.
    Usage: echo <text> > <filename>
    Note: Redirect symbol '>' must be used for file writing.
    """
    if '>' not in args:
        print("Usage: echo <text> > <filename>")
        return
    
    redirect_index = args.index('>')
    text_to_write = ' '.join(args[:redirect_index])
    file_path = args[redirect_index + 1]
    
    try:
        with open(file_path, 'w') as f:
            f.write(text_to_write)
        print(f"Content written to: {file_path}")
    except Exception as e:
        print(f"echo: {e}")
# Add this function to your filesystem.py file
def rmdir(args):
    """Remove an empty directory. If not empty, use rmdir -r to remove recursively.
    Usage: rmdir <path> or rmdir -r <path>
    """
    if not args:
        print('rmdir: missing operand')
        return

    # Check for the -r flag, which is a common usage
    if args[0] == '-r':
        rm(args)  # Call the existing rm function with the recursive flag
    else:
        # If no -r flag, try to remove as an empty directory
        path = args[0]
        if os.path.exists(path):
            try:
                os.rmdir(path)
                print(f"Removed directory: {path}")
            except OSError as e:
                # Provide a helpful error message if the directory is not empty
                if "Directory not empty" in str(e):
                    print(f"rmdir: failed to remove '{path}': Directory not empty. Use `rmdir -r {path}` to remove recursively.")
                else:
                    print(f"rmdir: {e}")
        else:
            print(f"rmdir: cannot remove '{path}': No such file or directory")        