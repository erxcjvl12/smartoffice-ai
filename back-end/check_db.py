"""检查数据库连接 + 查询 users 表"""
import asyncio
import asyncmy
import os
from dotenv import load_dotenv
load_dotenv(dotenv_path=r'd:\AI项目开发\back-end\.env')


async def main():
    print('=' * 60)
    print('MySQL 连接配置（来自 .env）')
    print('=' * 60)
    print(f'  HOST     : {os.getenv("MYSQL_HOST", "127.0.0.1")}')
    print(f'  PORT     : {os.getenv("MYSQL_PORT", "3306")}')
    print(f'  USER     : {os.getenv("MYSQL_USER", "root")}')
    print(f'  PASSWORD : {"*" * len(os.getenv("MYSQL_PASSWORD", "")) or "(空)"}')
    print(f'  DATABASE : {os.getenv("MYSQL_DATABASE", "ai_office_assistant")}')
    print()

    try:
        conn = await asyncmy.connect(
            host=os.getenv('MYSQL_HOST', '127.0.0.1'),
            port=int(os.getenv('MYSQL_PORT', '3306')),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', ''),
            database=os.getenv('MYSQL_DATABASE', 'ai_office_assistant'),
            charset='utf8mb4',
        )
    except Exception as e:
        print(f'[ERROR] 连接失败: {type(e).__name__}: {e}')
        print()
        print('可能原因：')
        print('  1. MySQL 服务未启动（请在 Windows 服务中启动 MySQL）')
        print('  2. .env 中 MYSQL_PASSWORD 与 Navicat"本地BD"连接的密码不一致')
        print('  3. 端口 3306 被占用或被防火墙拦截')
        print()
        # 尝试无密码连接
        print('--- 尝试无密码连接 ---')
        try:
            conn = await asyncmy.connect(
                host=os.getenv('MYSQL_HOST', '127.0.0.1'),
                port=int(os.getenv('MYSQL_PORT', '3306')),
                user=os.getenv('MYSQL_USER', 'root'),
                password='',
                database=os.getenv('MYSQL_DATABASE', 'ai_office_assistant'),
                charset='utf8mb4',
            )
            print('无密码连接成功！请将 MYSQL_PASSWORD 留空')
        except Exception as e2:
            print(f'无密码也失败: {type(e2).__name__}: {e2}')
            return

    print('[OK] MySQL 连接成功！')
    print()

    async with conn.cursor() as cur:
        # 版本
        await cur.execute('SELECT VERSION()')
        ver = (await cur.fetchone())[0]
        print(f'MySQL 版本: {ver}')
        print()

        # 数据库列表
        print('--- 当前服务器所有数据库 ---')
        await cur.execute('SHOW DATABASES')
        for (db,) in await cur.fetchall():
            mark = '  <- 目标' if db == os.getenv('MYSQL_DATABASE') else ''
            print(f'  {db}{mark}')
        print()

        # 检查 users 表
        print('--- 检查 users 表 ---')
        await cur.execute("SHOW TABLES LIKE 'users'")
        if not await cur.fetchone():
            print('users 表不存在！')
            print()
            print('需要运行初始化脚本：')
            print('  cd d:\\AI项目开发\\back-end')
            print('  python scripts\\init_db.py')
            await conn.ensure_closed()
            return

        print('users 表存在 ✓')
        print()

        # 表结构
        print('--- users 表结构 ---')
        await cur.execute('DESCRIBE users')
        for row in await cur.fetchall():
            print(f'  {row}')
        print()

        # 记录数
        await cur.execute('SELECT COUNT(*) FROM users')
        count = (await cur.fetchone())[0]
        print(f'--- users 表当前共 {count} 条记录 ---')
        print()

        if count > 0:
            print('--- 所有用户记录（按 ID 倒序，最多 20 条）---')
            print(f'  {"ID":<5} {"用户名":<15} {"邮箱":<30} {"手机":<15} {"状态":<5} {"角色":<10} {"注册时间":<20}')
            print('  ' + '-' * 100)
            await cur.execute(
                'SELECT id, username, email, phone, status, role, created_at '
                'FROM users ORDER BY id DESC LIMIT 20'
            )
            for row in await cur.fetchall():
                print(f'  {row[0]:<5} {str(row[1]):<15} {str(row[2]):<30} {str(row[3] or "-"):<15} {str(row[4]):<5} {str(row[5]):<10} {str(row[6]):<20}')
            print()

            # 关键提示
            print('=' * 60)
            print('⚠️  重要提示')
            print('=' * 60)
            print('如果您在网页上注册了账户但表中没有记录，')
            print('可能原因：')
            print('  1. 前端目前仍使用 mock store（stores/user.ts），')
            print('     数据只存到 localStorage，没真正调用后端 API')
            print('  2. 解决方法：')
            print('     a) 启动后端: cd back-end && python -m app.main')
            print('     b) 修改前端 user store，让 register() 改为调用')
            print('        axios.post("/api/v1/auth/register", payload)')
            print('     c) 重启前端，再次注册即可落库')
        else:
            print('users 表为空，暂无任何注册记录')
            print()
            print('如果您刚在网页上注册了账户但这里没有，')
            print('说明前端 register() 调用的是 mock store，')
            print('需要让前端改为调用真实后端 API 才会落库。')

    await conn.ensure_closed()


asyncio.run(main())
