# Practice:  docker build -t edar . && docker run --rm edar
# Mine:      docker run -d --restart unless-stopped -p 8091:8091 -v ~/.bittensor/wallets:/root/.bittensor/wallets:ro -v edar:/m -v "$PWD/mymodel.py:/edar/mymodel.py:ro" edar \
#              python simpul.py miner --netuid 823 --wallet WALLET --hotkey HOTKEY --ip YOUR_PUBLIC_IP --port 8091 --folder /m --model mymodel
FROM python:3.12-slim
WORKDIR /edar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1
CMD ["python", "latihan.py", "model_awal", "6"]
