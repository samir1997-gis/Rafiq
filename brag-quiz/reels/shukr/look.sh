# look.sh WORK NAME t1 t2…: stills of the finished picture
W=$1; n=$2; shift 2; cd $(dirname $0); python3 - $W $n "$@" <<'P'
import sys,subprocess; from caps import graph
W,n,*T=sys.argv[1:]; ins,fc,o=graph(n,W); fs=[]
for k,t in enumerate(T):
    f=f"{W}/{n}/l{k}.jpg"; fs+=["-i",f]
    subprocess.run(["ffmpeg","-v","error","-y","-copyts","-ss",t,"-i",f"{W}/{n}/cut.mov",*ins,"-filter_complex",fc+f";{o}trim=start={t},scale=300:-2[z]","-map","[z]","-frames:v","1",f],check=True)
subprocess.run(["ffmpeg","-v","error","-y",*fs,"-filter_complex",f"hstack={len(T)}",f"{W}/{n}/look.jpg"],check=True)
P
