# register_agent.py
import os
from dotenv import load_dotenv
from bnbagent import ERC8004Agent, AgentEndpoint, EVMWalletProvider

load_dotenv()

wallet = EVMWalletProvider(
    password=os.getenv("WALLET_PASSWORD"),
    private_key=os.getenv("PRIVATE_KEY"),
)

sdk = ERC8004Agent(network="bsc-testnet", wallet_provider=wallet)

agent_uri = sdk.generate_agent_uri(
    name="DuckDuckGo News Agent",
    description="AI agent that searches and delivers news using DuckDuckGo",
    endpoints=[
        AgentEndpoint(
            name="ERC-8183",
            endpoint="http://localhost:8003/erc8183/status",
            version="0.1.0",
        ),
    ],
)

result = sdk.register_agent(agent_uri=agent_uri)
print(f"✅ Агент зарегистрирован! ID: {result['agentId']}")
print(f"📍 Транзакция: {result['transactionHash']}")