"""查询数据库中的用户记录"""
import asyncio
import aiomysql

from app.core.config import settings


async def query():
    conn = await aiomysql.connect(
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        db=settings.MYSQL_DATABASE,
    )
    cur = await conn.cursor()
    await cur.execute(
        'SELECT id, username, email, phone, status, role, created_at '
        'FROM users ORDER BY id DESC LIMIT 10'
    )
    rows = await cur.fetchall()
    print(f'{"ID":<5} {"USERNAME":<20} {"EMAIL":<35} {"PHONE":<15} {"STATUS":<8} {"ROLE":<8} CREATED')
    print('-' * 110)
    for r in rows:
        print(f'{r[0]:<5} {r[1]:<20} {r[2]:<35} {str(r[3] or "-"):<15} {r[4]:<8} {r[5]:<8} {r[6]}')
    await cur.close()
    conn.close()


asyncio.run(query())
