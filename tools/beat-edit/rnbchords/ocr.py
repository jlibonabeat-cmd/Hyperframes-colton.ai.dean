import subprocess, json, re, sys, os
from concurrent.futures import ThreadPoolExecutor
fs=sorted(os.listdir("clk"))
def o(f):
    r=subprocess.run(["tesseract",f"clk/{f}","-","--psm","7","-c","tessedit_char_whitelist=0123456789:"],capture_output=True,text=True).stdout.strip()
    return r
with ThreadPoolExecutor(4) as ex: res=list(ex.map(o,fs))
json.dump(res,open("clock.json","w")); print(len(res), res[:5], res[700:705])
