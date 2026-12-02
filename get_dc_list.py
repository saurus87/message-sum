"""Вытянуть актуальный список Telegram Data Center IP-адресов.

Запуск: python3 get_dc_list.py
Требует .env с TELETHON_API_ID и TELETHON_API_HASH.
Авторизация НЕ нужна — DC-опции возвращаются до auth.
"""

import asyncio
import sys
from dotenv import load_dotenv

from telethon import TelegramClient, functions
from telethon.tl.types import DcOption

load_dotenv()

# Берём из настроек проекта
from config.settings import settings

client = TelegramClient(
    ":memory:",  # Не сохраняем сессию
    settings.telethon_api_id,
    settings.telethon_api_hash,
)


async def get_dc_list():
    print("🔌 Подключение к Telegram...")
    await client.connect()
    print("✅ Подключено!\n")

    # Запрашиваем конфигурацию — в ней список всех DC
    print("📡 Запрос DC-опций...")
    config = await client(functions.help.GetConfigRequest())

    print("=" * 70)
    print("TELEGRAM DATA CENTERS")
    print("=" * 70)
    print()

    # dc_options — список всех доступных IP
    dc_options = config.dc_options

    # Группируем по ID DC
    dc_groups = {}
    for option in dc_options:
        if option.id not in dc_groups:
            dc_groups[option.id] = []
        dc_groups[option.id].append(option)

    for dc_id in sorted(dc_groups.keys()):
        options = dc_groups[dc_id]
        print(f"DC{dc_id}:")
        for opt in options:
            addr_type = "IPv6" if opt.ipv6 else "IPv4"
            flags = []
            if opt.cdn:
                flags.append("CDN")
            if opt.media_only:
                flags.append("media_only")
            if opt.tcpo_only:
                flags.append("tcpo_only")
            if opt.static:
                flags.append("static")
            if opt.secret:
                flags.append("proxy")
            flag_str = f" [{', '.join(flags)}]" if flags else ""
            print(f"  {opt.ip_address}:{opt.port}  ({addr_type}){flag_str}")
        print()

    # Блок для .env — только основные IPv4 без CDN
    print("=" * 70)
    print("БЛОК ДЛЯ .env (IPv4, основной трафик):")
    print("=" * 70)
    print()
    print("Telegram DC-адреса для маршрутизации:")
    print()

    for dc_id in sorted(dc_groups.keys()):
        options = dc_groups[dc_id]
        for opt in options:
            if not opt.ipv6 and not opt.cdn:
                print(f"  {opt.ip_address}:{opt.port}  # DC{dc_id}")

    print()
    print("=" * 70)
    print("iptables-пример:")
    print("=" * 70)
    print()
    print("iptables -t nat -A OUTPUT -d 149.154.167.0/24 -j REDIRECT ...")
    print("iptables -t nat -A OUTPUT -d 149.154.168.0/24 -j REDIRECT ...")

    await client.disconnect()


if __name__ == "__main__":
    try:
        asyncio.run(get_dc_list())
    except Exception as e:
        print(f"❌ Ошибка: {e}", file=sys.stderr)
        sys.exit(1)
