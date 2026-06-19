# get_result.py
import os
from dotenv import load_dotenv
from bnbagent.erc8183 import ERC8183Client
from bnbagent.wallets import EVMWalletProvider

load_dotenv()

wallet = EVMWalletProvider(
    password=os.getenv("WALLET_PASSWORD"),
    private_key=os.getenv("PRIVATE_KEY"),
)

client = ERC8183Client(wallet, network="bsc-testnet")

job_id = "ваш_job_id"  # Вставьте ID из предыдущего шага

# Проверяем статус
status = client.get_job_status(job_id)
print(f"Статус задания: {status}")

# Получаем результат (если задание выполнено)
result = client.get_job_response(job_id)
print("Результат:")
print(result)