conda activate voice2txt
export http_proxy="http://172.27.48.1:7897" https_proxy="http://172.27.48.1:7897" all_proxy="socks5://172.27.48.1:7897"
export LD_LIBRARY_PATH=/home/wfw/miniforge3/envs/voice2txt/lib/python3.10/site-packages/nvidia/cudnn/lib:/home/wfw/miniforge3/envs/voice2txt/lib/python3.10/site-packages/ctranslate2.libs:$LD_LIBRARY_PATH
