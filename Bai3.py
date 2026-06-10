import logging
from typing import List, Dict

# Cấu hình Logging
logging.basicConfig(
    filename='tournament_app.log',
    level=logging.INFO,
    format='[%(asctime)s] - [%(levelname)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Dữ liệu mô phỏng
matches_db: List[Dict] = [
    {
        "match_id": "M01",
        "team_a": "T1",
        "team_b": "GenG",
        "score_a": 2,
        "score_b": 1,
        "status": "Completed"
    },
    {
        "match_id": "M02",
        "team_a": "JDG",
        "team_b": "BLG",
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
]

def display_matches(match_list: List[Dict]) -> None:
    """
    Hiển thị danh sách trận đấu và kết quả dưới dạng bảng.
    """
    if not match_list:
        print("\nHiện chưa có trận đấu nào trong hệ thống.")
        logging.info("User viewed the match list (empty).")
        return

    print("\n--- LỊCH THI ĐẤU & KẾT QUẢ ---")
    print(f"{'Mã trận':<10} | {'Đội A':<15} | {'Đội B':<15} | {'Tỷ số':<7} | {'Trạng thái'}")
    print("-" * 70)
    
    for match in match_list:
        match_id = match.get('match_id', 'N/A')
        team_a = match.get('team_a', 'N/A')
        team_b = match.get('team_b', 'N/A')
        status = match.get('status', 'N/A')
        
        try:
            score = f"{match['score_a']}-{match['score_b']}"
        except KeyError as e:
            logging.error(f"Missing key in match data: {e}")
            score = "?-?"

        print(f"{match_id:<10} | {team_a:<15} | {team_b:<15} | {score:<7} | {status}")
    
    logging.info("User viewed the match list.")

def add_match(match_list: List[Dict]) -> None:
    """
    Thêm trận đấu mới vào danh sách hiện tại. Kiểm tra trùng lặp và dữ liệu rỗng.
    """
    print("\n--- THÊM TRẬN ĐẤU MỚI ---")
    match_id = input("Nhập mã trận đấu: ").strip()
    
    if not match_id:
        print("\nMã trận đấu không được để trống.")
        logging.warning("User tried to add a match with empty match ID.")
        return

    # Kiểm tra trùng lặp
    for match in match_list:
        if match.get("match_id") == match_id:
            print(f"\nLỗi: Mã trận đấu {match_id} đã tồn tại.")
            logging.warning(f"Match ID {match_id} already exists.")
            return

    team_a = input("Nhập tên Đội A: ").strip()
    team_b = input("Nhập tên Đội B: ").strip()

    if not team_a or not team_b:
        print("\nTên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    new_match = {
        "match_id": match_id,
        "team_a": team_a,
        "team_b": team_b,
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
    match_list.append(new_match)
    print(f"\nThành công: Đã thêm trận đấu {match_id}.")
    logging.info(f"Match {match_id} added successfully")

def update_score(match_list: List[Dict]) -> None:
    """
    Cập nhật tỷ số cho một trận đấu cụ thể. Có bẫy lỗi ValueError khi nhập sai định dạng số.
    """
    print("\n--- CẬP NHẬT TỶ SỐ TRẬN ĐẤU ---")
    match_id = input("Nhập mã trận đấu cần cập nhật: ").strip()
    
    # Tìm trận đấu
    target_match = None
    for match in match_list:
        if match.get("match_id") == match_id:
            target_match = match
            break
            
    if not target_match:
        print(f"\nKhông tìm thấy trận đấu mang mã {match_id}.")
        logging.warning(f"User tried to update non-existing match {match_id}")
        return

    print(f"\nTrận đấu: {target_match.get('team_a')} vs {target_match.get('team_b')} ({target_match.get('status')})")

    # Hàm phụ trợ nội bộ để xử lý nhập điểm an toàn
    def get_valid_score(team_name: str) -> int:
        while True:
            score_input = input(f"Nhập điểm {team_name}: ").strip()
            try:
                score = int(score_input)
                if score < 0:
                    print("\nĐiểm số phải lớn hơn hoặc bằng 0.")
                    logging.error(f"Negative score input detected: {score}")
                    continue
                return score
            except ValueError as e:
                print("\nĐiểm số phải là số nguyên. Vui lòng nhập lại.")
                logging.error(f"Invalid score input. Error: {e}")

    score_a = get_valid_score("Đội A")
    score_b = get_valid_score("Đội B")

    # Bẫy 1 - Lỗi Logic Ẩn: Xử lý trạng thái khi tỷ số 0-0
    if score_a == 0 and score_b == 0:
        confirm = input("\nTỷ số đang là 0-0. Trọng tài có xác nhận trận đã hoàn thành không? (y/n): ").strip().lower()
        if confirm == 'y':
            target_match['status'] = "Completed"
        else:
            target_match['status'] = "Pending"
    else:
        target_match['status'] = "Completed"

    target_match['score_a'] = score_a
    target_match['score_b'] = score_b
    
    print(f"\nThành công: Đã cập nhật tỷ số trận đấu {match_id}.")
    logging.info(f"Match {match_id} score updated successfully")

def determine_winner(match: Dict) -> str:
    """
    Xác định đội thắng cuộc dựa trên dictionary trận đấu.
    """
    if match.get("status") == "Pending":
        return "Not Started"
        
    try:
        score_a = match['score_a']
        score_b = match['score_b']
    except KeyError:
        return "Data Error"

    if score_a > score_b:
        return match.get("team_a", "Unknown")
    elif score_b > score_a:
        return match.get("team_b", "Unknown")
    else:
        return "Draw"

def generate_report(match_list: List[Dict]) -> None:
    """
    Thống kê và báo cáo các trận đấu đã hoàn thành.
    """
    print("\n--- BÁO CÁO THỐNG KÊ GIẢI ĐẤU ---")
    completed_count = 0
    
    for match in match_list:
        if match.get("status") == "Completed":
            completed_count += 1
            winner = determine_winner(match)
            team_a = match.get('team_a', 'N/A')
            team_b = match.get('team_b', 'N/A')
            try:
                score = f"{match['score_a']}-{match['score_b']}"
            except KeyError:
                score = "?-?"
                
            print(f"{match.get('match_id')}: {team_a} {score} {team_b} | Kết quả: {winner}")

    if completed_count == 0:
        print("Chưa có trận đấu nào hoàn thành.")
        
    print(f"\nTổng số trận đã hoàn thành: {completed_count}")
    logging.info("User generated tournament report.")

def main():
    """
    Vòng lặp menu chính của chương trình.
    """
    while True:
        print("\n===== HỆ THỐNG QUẢN LÝ GIẢI ĐẤU RIKKEI ESPORTS =====")
        print("1. Hiển thị lịch thi đấu & Kết quả")
        print("2. Thêm trận đấu mới")
        print("3. Cập nhật tỷ số trận đấu")
        print("4. Báo cáo thống kê")
        print("5. Thoát chương trình")
        print("==================================================")
        
        choice_input = input("Chọn chức năng (1-5): ").strip()
        
        try:
            choice = int(choice_input)
            if choice < 1 or choice > 5:
                raise ValueError("Out of range")
        except ValueError:
            print("\nLựa chọn không hợp lệ. Vui lòng nhập số từ 1 đến 5.")
            logging.warning("Invalid menu choice selected")
            continue

        if choice == 1:
            display_matches(matches_db)
        elif choice == 2:
            add_match(matches_db)
        elif choice == 3:
            update_score(matches_db)
        elif choice == 4:
            generate_report(matches_db)
        elif choice == 5:
            print("\nĐang đóng hệ thống. Tạm biệt!")
            logging.info("System closed and exited.")
            break

if __name__ == "__main__":
    main()