# -*- coding: utf-8 -*-
import os

FILE_PATH = 'member_list.txt'

# --- 報告範本 ---
REPORT_TEMPLATE = """📌學青民數回報
主日第二堂：(未統計)
學青中午聚會：(未統計)

📍國中小組民數回報

主日第二堂：
小家
成員A
成員B

學青中午聚會：
小家
成員A
成員B

📍高中/大專小組民數回報

主日第二堂：
小家
成員C
成員D

學青中午聚會：
小家
成員C
成員D
"""

def _count_and_update_report():
    """
    內部函式：讀取檔案，統計狀態為 'v' 的成員，並更新檔案頂部的總數。
    """
    if not os.path.exists(FILE_PATH):
        return

    try:
        with open(FILE_PATH, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        sunday_count = 0
        noon_count = 0
        in_sunday_section = False
        in_noon_section = False

        for line in lines:
            stripped_line = line.strip()
            if stripped_line.startswith('主日第二堂：'):
                in_sunday_section = True
                in_noon_section = False
                continue
            elif stripped_line.startswith('學青中午聚會：'):
                in_noon_section = True
                in_sunday_section = False
                continue
            elif stripped_line.startswith('📍'):
                in_sunday_section = False
                in_noon_section = False
                continue

            if stripped_line and not stripped_line.endswith('：') and not stripped_line.startswith(('📌', '📍')) and stripped_line != '小家':
                parts = stripped_line.split()
                if len(parts) > 1 and parts[-1].lower() == 'v':
                    if in_sunday_section:
                        sunday_count += 1
                    elif in_noon_section:
                        noon_count += 1
        
        for i, line in enumerate(lines):
            if line.strip().startswith('主日第二堂：'):
                lines[i] = f"主日第二堂：{sunday_count}人\n"
                break
        for i, line in enumerate(lines):
            if line.strip().startswith('學青中午聚會：'):
                lines[i] = f"學青中午聚會：{noon_count}人\n"
                break

        with open(FILE_PATH, 'w', encoding='utf-8') as f:
            f.writelines(lines)

    except Exception as e:
        print(f"[自動統計錯誤：{e}]")


def reset_report():
    """清除所有成員狀態並重設統計"""
    if not os.path.exists(FILE_PATH):
        try:
            with open(FILE_PATH, 'w', encoding='utf-8') as f:
                f.write(REPORT_TEMPLATE)
            print(f"檔案 '{FILE_PATH}' 不存在，已從預設範本建立。")
        except Exception as e:
            print(f"建立檔案時發生錯誤：{e}")
        return

    new_lines = []
    try:
        with open(FILE_PATH, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        top_summary_reset_count = 0
        for line in lines:
            stripped_line = line.strip()

            if (stripped_line.startswith('主日第二堂：') or stripped_line.startswith('學青中午聚會：')) and top_summary_reset_count < 2:
                header = stripped_line.split('：')[0]
                new_lines.append(f"{header}：(未統計)\n")
                top_summary_reset_count += 1
                continue

            if stripped_line and not stripped_line.startswith(('📌', '📍')) and not stripped_line.endswith('：') and stripped_line != '小家':
                parts = stripped_line.split()
                name = " ".join(parts[:-1]) if len(parts) > 1 else parts[0]
                new_lines.append(f"{name}\n")
            else:
                new_lines.append(line)

        with open(FILE_PATH, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        print(f"報告檔案 '{FILE_PATH}' 的狀態已成功清除。")
    except Exception as e:
        print(f"重設報告時發生錯誤：{e}")


def show_report():
    """自動統計後，直接讀取並顯示 member_list.txt 的內容"""
    _count_and_update_report()
    
    print(f"--- 顯示 '{FILE_PATH}' (已自動更新) ---")
    if not os.path.exists(FILE_PATH):
        print(f"(檔案不存在，請使用 /reset 建立)")
        print("-" * 20)
        return
    try:
        with open(FILE_PATH, 'r', encoding='utf-8') as f:
            print(f.read())
    except Exception as e:
        print(f"讀取檔案時發生錯誤：{e}")
    print("-" * 20)


def update_member(meeting_type, name, status):
    """直接在 member_list.txt 中更新指定成員的狀態，並自動重新統計"""
    if not os.path.exists(FILE_PATH):
        print(f"錯誤：找不到檔案 '{FILE_PATH}'。請先使用 /reset 建立。")
        return

    meeting_map = {'主日': '主日第二堂：', '中午': '學青中午聚會：'}
    if meeting_type not in meeting_map:
        print(f"錯誤：無效的聚會類型 '{meeting_type}'。請使用 '主日' 或 '中午'。")
        return

    target_meeting_header = meeting_map[meeting_type]
    lines = []
    found = False
    try:
        with open(FILE_PATH, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        in_correct_meeting = False
        name_word_count = len(name.split())
        for i, line in enumerate(lines):
            stripped_line = line.strip()
            if stripped_line.endswith('：') and not stripped_line.startswith('📌'):
                in_correct_meeting = (stripped_line == target_meeting_header)
            
            if in_correct_meeting:
                line_words = stripped_line.split()
                if len(line_words) >= name_word_count:
                    line_name_part = " ".join(line_words[:name_word_count])
                    if line_name_part.lower() == name.lower():
                        original_name = line_name_part
                        lines[i] = f"{original_name} {status}\n"
                        found = True

        if found:
            with open(FILE_PATH, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            print(f"成功更新成員 '{name}' 狀態為 '{status}'。")
            _count_and_update_report()
            print("報告已自動重新統計。")
        else:
            print(f"錯誤：在所有 '{meeting_type}' 區塊中都找不到成員 '{name}'。")
    except Exception as e:
        print(f"更新時發生錯誤：{e}")


def print_instructions():
    """顯示操作說明"""
    print("\n歡迎使用學青民數回報管理器！")
    print("每次更新或顯示報告時，都會自動統計人數。")
    print(f"所有操作將直接讀寫 '{FILE_PATH}' 檔案。")
    print("您可以使用的指令如下：")
    print("  /reset                 - 清除所有成員的狀態。")
    print("  /show                  - 自動統計並顯示報告檔案的完整內容。")
    print("  /update <名字> <聚會> <狀態>")
    print("                         - 更新成員狀態 (聚會: 主日/中午)。")
    print("  /help                  - 顯示此幫助訊息。")
    print("  /exit                  - 退出程式。")
    print("-" * 20)


def main():
    """程式主迴圈"""
    print_instructions()
    while True:
        try:
            user_input = input("> ").strip()
            if not user_input: continue

            parts = user_input.split()
            command = parts[0].lower()

            if command == '/exit':
                print("程式結束。" )
                break
            elif command == '/reset':
                reset_report()
            elif command == '/show':
                show_report()
            elif command == '/help':
                print_instructions()
            elif command == '/update':
                if len(parts) >= 4:
                    name = " ".join(parts[1:-2])
                    meeting_type = parts[-2]
                    status = parts[-1]
                    update_member(meeting_type, name, status)
                else:
                    print("語法錯誤。用法：/update <名字> <聚會> <狀態>")
            else:
                print(f"未知指令 '{command}'。")
        
        except KeyboardInterrupt:
            print("\n偵測到中斷指令，程式結束。")
            break
        except Exception as e:
            print(f"發生未預期的錯誤：{e}")


if __name__ == "__main__":
    main()