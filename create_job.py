# create_job.py
import os
import time
from dotenv import load_dotenv
from bnbagent.erc8183 import ERC8183Client
from bnbagent.wallets import EVMWalletProvider

load_dotenv()

# Кошелек клиента (может быть другой, чем у агента)
wallet = EVMWalletProvider(
    password=os.getenv("WALLET_PASSWORD"),
    private_key=os.getenv("PRIVATE_KEY"),
)

client = ERC8183Client(wallet, network="bsc-testnet")

# Адрес вашего зарегистрированного агента (из шага 3)
AGENT_ADDRESS = "0x...ваш_адрес_агента..."

# Создаем задание - поиск новостей
budget = 1 * (10 ** client.token_decimals())  # 1 U (токен)
expired_at = int(time.time()) + 3600  # Через час

description = "search: BNB Chain latest news"  # Запрос для поиска

print("🚀 Создание задания...")
result = client.create_job(
    provider=AGENT_ADDRESS,
    expired_at=expired_at,
    description=description
)
job_id = result["jobId"]
print(f"✅ Задание создано! ID: {job_id}")

# Регистрация задания
client.register_job(job_id)
print("📝 Задание зарегистрировано в роутере")

# Оплата задания
client.set_budget(job_id, budget)
client.fund(job_id, budget)
print(f"💰 Оплачено {budget} токенов")

print("⏳ Ожидайте выполнения задания агентом...")