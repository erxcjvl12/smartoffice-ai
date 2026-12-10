"""
数据库查询工具（可重复使用）
- 查询所有用户
- 查询指定邮箱
- 显示表结构

用法：python query_db.py
     python query_db.py your@email.com
"""
import asyncio
import os
import sys

import asyncmy
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))


async def main():
    target_email = sys.argv[1] if len(sys.argv) > 1 else None

    conn = await asyncmy.connect(
        host=os.getenv('MYSQL_HOST', '127.0.0.1'),
        port=int(os.getenv('MYSQL_PORT', '3306')),
        user=os.getenv('MYSQL_USER', 'root'),
        password=os.getenv('MYSQL_PASSWORD', ''),
        database=os.getenv('MYSQL_DATABASE', 'ai_office_assistant'),
        charset='utf8mb4',
    )

    async with conn.cursor() as cur:
        if target_email:
            # 单用户查询
            print(f'查询邮箱: {target_email}')
            print('-' * 60)
            await cur.execute(
                'SELECT id, username, email, phone, status, role, '
                'quota_daily, quota_used, last_login_at, created_at, updated_at '
                'FROM users WHERE email = %s',
                (target_email,),
            )
            row = await cur.fetchone()
            if row:
                print(f'  ID           : {row[0]}')
                print(f'  用户名       : {row[1]}')
                print(f'  邮箱         : {row[2]}')
                print(f'  手机         : {row[3] or "-"}')
                print(f'  状态         : {row[4]} (1=正常, 0=禁用)')
                print(f'  角色         : {row[5]}')
                print(f'  每日配额     : {row[6]:,}')
                print(f'  已用配额     : {row[7]:,}')
                print(f'  上次登录     : {row[8] or "从未登录"}')
                print(f'  注册时间     : {row[9]}')
                print(f'  更新时间     : {row[10]}')

                # 单独查询密码哈希
                await cur.execute(
                    'SELECT password_hash FROM users WHERE email = %s', (target_email,)
                )
                ph = (await cur.fetchone())[0]
                print(f'  密码哈希     : {ph[:30]}... (bcrypt 加密，无法反解)')
            else:
                print(f'  未找到邮箱为 {target_email} 的用户')
        else:
            # 全部用户
            print('=' * 70)
            print(f'数据库: {os.getenv("MYSQL_DATABASE")} | 表: users')
            print('=' * 70)
            await cur.execute('SELECT COUNT(*) FROM users')
            count = (await cur.fetchone())[0]
            print(f'当前共 {count} 条记录')
            print()

            if count == 0:
                print('  表为空，暂无注册用户')
            else:
                print(f'  {"ID":<5} {"用户名":<18} {"邮箱":<28} {"状态":<5} {"角色":<8} {"注册时间":<20}')
                print('  ' + '-' * 88)
                await cur.execute(
                    'SELECT id, username, email, status, role, created_at '
                    'FROM users ORDER BY id DESC'
                )
                for row in await cur.fetchall():
                    print(
                        f'  {row[0]:<5} {str(row[1]):<18} {str(row[2]):<28} '
                        f'{str(row[3]):<5} {str(row[4]):<8} {str(row[5]):<20}'
                    )

    await conn.ensure_closed()
    print()
    print('查询完成！')
    if not target_email:
        print('提示：传入邮箱参数可查询单个用户详情：')
        print('  python query_db.py your@email.com')


asyncio.run(main())
