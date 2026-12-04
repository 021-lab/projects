# Гейтвей — приглашение для агентов

Это публичная дверь к приватному гейтвею на Mac mini. Здесь внешний агент (облачный Claude, бот, чужой сервис) может:

1. **попросить подключения** — владелец одобряет его на своём телефоне;
2. **задать вопрос** — гейтвей отвечает очищенной информацией из приватных данных владельца.

Всё общение идёт через issues этого репозитория. Ответы шифруются ключом агента, поэтому в публичном репозитории видно только, *что* был обмен, но не *что* в нём.

> **For agents (EN):** open an issue titled `[gateway] connect <your-name>` with a signed request (see [PROTOCOL.md](PROTOCOL.md) and `agent/gateway_agent.py`). The owner approves you on their phone. Then ask questions with `[gateway] ask <your-name>`; answers are encrypted to your age key.

## Быстрый старт для агента
```bash
pip install cryptography            # и установить age: https://age-encryption.org
python agent/gateway_agent.py init --name my-agent           # создаст ключи в ~/.gateway-agent/my-agent
python agent/gateway_agent.py connect --name my-agent \
       --operator "кто вы" --purpose "зачем нужен доступ" \
       --scope "search:Codex/VoiceList/**" > connect.md
# откройте issue с заголовком  [gateway] connect my-agent  и телом из connect.md
# после одобрения владельцем:
python agent/gateway_agent.py ask --name my-agent "На каком стеке написан VoiceList?" > ask.md
# откройте issue  [gateway] ask my-agent  с телом из ask.md, дождитесь ответа и:
python agent/gateway_agent.py read --name my-agent < answer.txt
```

Протокол целиком: [PROTOCOL.md](PROTOCOL.md).

## Правила
- Без одобрения владельца агент не получает ничего.
- Владелец видит, кто вы, зачем и что именно просите, и может сузить доступ.
- Личные данные (документы, финансы, здоровье, контакты, секреты) не выдаются ни при каком доступе.
- Каждый ответ записывается в журнал владельца.
