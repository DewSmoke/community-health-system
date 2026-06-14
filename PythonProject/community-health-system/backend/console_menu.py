from console_modules.auth_db import register_user, login_user, change_password
from console_modules.db_utils import init_database, backup_database, restore_database
from console_modules.entry_edit import add_health_record, edit_health_record
from console_modules.query_delete_filter import query_health_record, delete_health_record, batch_delete_invalid_records, filter_sort_records
from console_modules.stats_export_viz import print_statistics, export_to_csv, export_to_txt, plot_statistics


def print_main_menu():
    print('\n' + '=' * 40)
    print('社区健康检测管理信息系统')
    print('=' * 40)
    print('1. 用户登录权限模块')
    print('2. 居民健康信息新增录入模块')
    print('3. 居民健康信息查询模块')
    print('4. 健康数据修改编辑模块')
    print('5. 健康记录删除管理模块')
    print('6. 多条件筛选+数据排序模块')
    print('7. 健康数据统计分析模块')
    print('8. 数据文件导出模块')
    print('9. 数据可视化图表展示模块')
    print('10. 系统初始化/数据库维护模块')
    print('0. 退出系统')
    print('=' * 40)


def main():
    init_database()
    current_user = None
    while True:
        print_main_menu()
        choice = input('请选择功能编号: ').strip()
        if choice == '1':
            print('\n1.1 登录  1.2 注册  1.3 修改密码')
            sub = input('请选择操作: ').strip()
            if sub == '1':
                current_user = login_user()
            elif sub == '2':
                register_user()
            elif sub == '3':
                if current_user:
                    change_password(current_user)
                else:
                    print('请先登录。')
            else:
                print('无效选择。')
        elif choice == '2':
            add_health_record()
        elif choice == '3':
            query_health_record()
        elif choice == '4':
            edit_health_record()
        elif choice == '5':
            print('1. 单条删除  2. 批量删除无效记录')
            sub = input('请选择: ').strip()
            if sub == '1':
                delete_health_record()
            elif sub == '2':
                batch_delete_invalid_records()
            else:
                print('无效选择。')
        elif choice == '6':
            filter_sort_records()
        elif choice == '7':
            print_statistics()
        elif choice == '8':
            print('1. 导出CSV  2. 导出TXT')
            sub = input('请选择: ').strip()
            if sub == '1':
                export_to_csv()
            elif sub == '2':
                export_to_txt()
            else:
                print('无效选择。')
        elif choice == '9':
            plot_statistics()
        elif choice == '10':
            print('1. 初始化数据库  2. 备份数据库  3. 恢复数据库')
            sub = input('请选择: ').strip()
            if sub == '1':
                init_database()
            elif sub == '2':
                backup_database()
            elif sub == '3':
                restore_database()
            else:
                print('无效选择。')
        elif choice == '0':
            print('退出系统，欢迎下次使用。')
            break
        else:
            print('无效选择，请重新输入。')


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('
已中断，程序退出。')
