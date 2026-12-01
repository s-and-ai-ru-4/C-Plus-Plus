import subprocess,sys
cmd=["g++","-std=c++17","work/R22-T008/test.cpp","-o","work/R22-T008/test"]
r=subprocess.run(cmd,capture_output=True,text=True)
open("work/R22-T008/build.log","w").write(r.stderr+r.stdout)
if r.returncode!=0: print("BUILD FAILED");print(r.stderr);sys.exit(1)
r2=subprocess.run(["./work/R22-T008/test"],capture_output=True,text=True)
print("checks: pass" if r2.returncode==0 else "FAIL")
sys.exit(r2.returncode)
