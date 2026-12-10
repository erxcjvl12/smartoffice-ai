"""清理测试用户（保留有意义的 5 个）"""
import asyncio
import os
import asyncmy
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))


async def cleanup():
    conn = await asyncmy.connect(
        host=os.getenv('MYSQL_HOST', '127.0.0.1'),
        port=int(os.getenv('MYSQL_PORT', '3306')),
        user=os.getenv('MYSQL_USER', 'root'),
        password=os.getenv('MYSQL_PASSWORD', ''),
        database=os.getenv('MYSQL_DATABASE', 'ai_office_assistant'),
    )
    async with conn.cursor() as cur:
        # 删除所有以 test/verify/rltest/browsertest 等开头的测试用户
        await cur.execute("""
            DELETE FROM users
            WHERE email REGEXP 'test[0-9]+@|rltest[0-9]+@|verify.*@|browsertest.*@|finalverify.*@|newrltest.*@|finalrltest.*@|viterestart.*@|ratelimittest.*@'
        """)
        deleted = cur.rowcount
        print(f"已删除 {deleted} 个测试用户")

        # 查看剩余
        await cur.execute("SELECT id, username, email, created_at FROM users ORDER BY id")
        rows = await cur.fetchall()
        print(f"剩余 {len(rows)} 个用户：")
        for r in rows:
            print(f"  ID={r[0]:<3} {r[1]:<20} {r[2]:<30} {r[3]}")

    await conn.ensure_closed()
    print("\n✓ 清理完成")


asyncio.run(cleanup())
