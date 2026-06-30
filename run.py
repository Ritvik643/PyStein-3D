import os
import sys
import subprocess
import venv

def main():
    # Define paths relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    venv_dir = os.path.join(script_dir, '.venv')
    requirements_file = os.path.join(script_dir, 'requirements.txt')
    main_file = os.path.join(script_dir, 'main.py')
    
    # 1. Create virtual environment if it doesn't exist
    if not os.path.exists(venv_dir):
        print(f"Creating virtual environment in: {venv_dir}")
        venv.create(venv_dir, with_pip=True)
    
    # 2. Get python and pip paths
    if os.name == 'nt':
        python_exe = os.path.join(venv_dir, 'Scripts', 'python.exe')
        pip_exe = os.path.join(venv_dir, 'Scripts', 'pip.exe')
    else:
        python_exe = os.path.join(venv_dir, 'bin', 'python')
        pip_exe = os.path.join(venv_dir, 'bin', 'pip')
        
    # 3. Install requirements
    print("Checking and installing game dependencies from requirements.txt...")
    if os.path.exists(requirements_file):
        subprocess.check_call([pip_exe, 'install', '-r', requirements_file])
    else:
        # Fallback installation of core requirements
        subprocess.check_call([pip_exe, 'install', 'pygame==2.5.1', 'moderngl==5.8.2', 'PyGLM==2.7.0', 'numpy==1.25.2', 'PyTMX==3.32'])
        
    # 4. Execute the game main.py
    print(f"Launching the game: {main_file}")
    
    # Run the game in the directory where main.py resides to preserve relative resource imports
    os.chdir(script_dir)
    subprocess.check_call([python_exe, 'main.py'])

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\nError running the game: {e}")
        sys.exit(1)
