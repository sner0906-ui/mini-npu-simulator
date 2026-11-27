
import json
import time


# N×N Cross 또는 X 패턴 자동 생성
def make_pattern(n, shape):
    if not isinstance(n, int) or n < 1:
        raise ValueError("N은 1 이상의 정수여야 합니다.")

    if shape not in ("Cross", "X"):
        raise ValueError("패턴 종류는 Cross 또는 X여야 합니다.")

    matrix = []

    for i in range(n):
        row = []
        for j in range(n):
            row.append(0)
        matrix.append(row)

    for i in range(n):
        if shape == "Cross":
            matrix[n // 2][i] = 1
            matrix[i][n // 2] = 1
        else:
            matrix[i][i] = 1
            matrix[i][n - 1 - i] = 1

    return matrix


# 자동 생성한 3x3 예제
pattern = make_pattern(3, "Cross")
filter_cross = make_pattern(3, "Cross")
filter_x = make_pattern(3, "X")


# MAC 연산 함수
def mac(pattern, filter_matrix):
    total = 0

    for i in range(len(pattern)):
        for j in range(len(pattern[i])):
            total += pattern[i][j] * filter_matrix[i][j]

    return total


# 라벨을 Cross 또는 X로 통일하는 함수
def normalize_label(label):
    label = label.strip().lower()

    if label in ("+", "cross"):
        return "Cross"
    elif label == "x":
        return "X"
    else:
        return "UNKNOWN"


# 모드 1: 사용자 직접 입력
def run_manual_mode():
    print("\n3x3 십자가 패턴")

    for row in pattern:
        print(row)

    print("가운데 숫자:", pattern[1][1])
    print("십자가 필터 MAC 점수:", mac(pattern, filter_cross))
    print("X 필터 MAC 점수:", mac(pattern, filter_x))

    # 필터 A 입력
    print("\n필터 A를 입력하세요.")
    filter_a = []

    for i in range(3):
        while True:
            numbers = input(f"{i + 1}행 (숫자 3개): ").split()

            if len(numbers) != 3:
                print("오류: 숫자를 정확히 3개 입력하세요.")
                continue

            try:
                row = []
                for number in numbers:
                    row.append(float(number))
            except ValueError:
                print("오류: 숫자만 입력하세요.")
                continue

            filter_a.append(row)
            break

    print("필터 A 저장 확인:")
    for row in filter_a:
        print(row)

    # 필터 B 입력
    print("\n필터 B를 입력하세요.")
    filter_b = []

    for i in range(3):
        while True:
            numbers = input(f"{i + 1}행 (숫자 3개): ").split()

            if len(numbers) != 3:
                print("오류: 숫자를 정확히 3개 입력하세요.")
                continue

            try:
                row = []
                for number in numbers:
                    row.append(float(number))
            except ValueError:
                print("오류: 숫자만 입력하세요.")
                continue

            filter_b.append(row)
            break

    print("필터 B 저장 확인:")
    for row in filter_b:
        print(row)

    # 비교할 패턴 입력
    print("\n비교할 패턴을 입력하세요.")
    input_pattern = []

    for i in range(3):
        while True:
            numbers = input(f"{i + 1}행 (숫자 3개): ").split()

            if len(numbers) != 3:
                print("오류: 숫자를 정확히 3개 입력하세요.")
                continue

            try:
                row = []
                for number in numbers:
                    row.append(float(number))
            except ValueError:
                print("오류: 숫자만 입력하세요.")
                continue

            input_pattern.append(row)
            break

    print("입력 패턴 저장 확인:")
    for row in input_pattern:
        print(row)

    # 사용자 입력 MAC 계산
    score_a = mac(input_pattern, filter_a)
    score_b = mac(input_pattern, filter_b)

    print("\n사용자 입력 MAC 연산 결과")
    print("필터 A 점수:", score_a)
    print("필터 B 점수:", score_b)

    epsilon = 1e-9

    if abs(score_a - score_b) < epsilon:
        print("판정 결과: 판정 불가 (동점)")
    elif score_a > score_b:
        print("판정 결과: 필터 A")
    else:
        print("판정 결과: 필터 B")

    # 모드 1 MAC 성능 측정
    print("\n3x3 MAC 성능 측정 (각 필터 100회 평균)")

    for name, selected_filter in (("A", filter_a), ("B", filter_b)):
        total_seconds = 0

        for i in range(100):
            start = time.perf_counter()
            mac(input_pattern, selected_filter)
            end = time.perf_counter()

            total_seconds += end - start

        average_ms = total_seconds / 100 * 1000
        print(f"필터 {name}: {average_ms:.6f} ms | N²=9")


# 모드 2: JSON 자동 분석
def run_json_mode():
    epsilon = 1e-9

    with open("data.json", "r", encoding="utf-8") as file:
        data = json.load(file)

    print("\nJSON 데이터 읽기 완료")
    print("필터 크기:", list(data["filters"].keys()))
    print("테스트 패턴 개수:", len(data["patterns"]))

    pass_count = 0
    failed_cases = []
    valid_cases = set()

    print("\nJSON 패턴과 필터 연결 및 MAC 점수")

    for case_id in data["patterns"]:
        size = case_id.split("_")[1]
        filter_key = f"size_{size}"

        selected_filters = data["filters"].get(filter_key)

        if selected_filters is None:
            reason = "해당 크기의 필터가 없음"
            print(case_id, "→", reason)
            print("  검증 결과: FAIL")
            print("  실패 사유:", reason)
            failed_cases.append((case_id, reason))
            continue

        print(case_id, "→", filter_key, list(selected_filters.keys()))

        # JSON에서 패턴과 필터 가져오기
        json_pattern = data["patterns"][case_id]["input"]
        json_cross = selected_filters["cross"]
        json_x = selected_filters["x"]

        # 배열 크기 검사
        n = int(size)
        size_ok = True

        for matrix in (json_pattern, json_cross, json_x):
            if not isinstance(matrix, list) or len(matrix) != n:
                size_ok = False
                break

            for row in matrix:
                if not isinstance(row, list) or len(row) != n:
                    size_ok = False
                    break

            if not size_ok:
                break

        if not size_ok:
            reason = "패턴 또는 필터의 행·열 크기 불일치"
            print("  검증 결과: FAIL")
            print("  실패 사유:", reason)
            failed_cases.append((case_id, reason))
            continue

        print("  배열 크기 검사: OK")

        # 숫자 형식 검사
        number_ok = True

        for matrix in (json_pattern, json_cross, json_x):
            for row in matrix:
                for value in row:
                    if type(value) not in (int, float):
                        number_ok = False
                        break

                if not number_ok:
                    break

            if not number_ok:
                break

        if not number_ok:
            reason = "숫자가 아닌 값 포함"
            print("  검증 결과: FAIL")
            print("  실패 사유:", reason)
            failed_cases.append((case_id, reason))
            continue

        print("  숫자 형식 검사: OK")
        valid_cases.add(case_id)

        # MAC 점수 계산
        cross_score = mac(json_pattern, json_cross)
        x_score = mac(json_pattern, json_x)

        print("  Cross MAC 점수:", cross_score)
        print("  X MAC 점수:", x_score)

        # epsilon을 이용한 판정
        if abs(cross_score - x_score) < epsilon:
            predicted = "UNDECIDED"
        elif cross_score > x_score:
            predicted = "Cross"
        else:
            predicted = "X"

        # 예상 정답 라벨 통일
        expected = normalize_label(data["patterns"][case_id]["expected"])

        # PASS/FAIL 검증 및 집계
        if predicted == expected:
            result = "PASS"
            pass_count += 1
        else:
            result = "FAIL"

            if predicted == "UNDECIDED":
                reason = "MAC 점수 차이가 epsilon보다 작아 판정 불가"
            else:
                reason = "예상 정답과 프로그램 판정 불일치"

            failed_cases.append((case_id, reason))

        print("  예상 정답:", expected)
        print("  프로그램 판정:", predicted)
        print("  검증 결과:", result)

    # 전체 결과 요약
    print("\nJSON 분석 최종 요약")
    print("전체 테스트:", len(data["patterns"]))
    print("PASS:", pass_count)
    print("FAIL:", len(failed_cases))

    print("\n실패한 케이스와 사유:")

    if not failed_cases:
        print("없음")
    else:
        for case_id, reason in failed_cases:
            print(f"- {case_id}: {reason}")

    # MAC 성능 측정
    print("\nMAC 성능 측정 (각 크기별 100회 반복)")

    for n in (3, 5, 13, 25):
        if n == 3:
            test_pattern = pattern
            test_filter = filter_cross
        else:
            benchmark_id = f"size_{n}_2"

            if benchmark_id not in valid_cases:
                print(f"{n}x{n} | 성능 측정 생략: 테스트 데이터 형식 오류")
                continue

            test_pattern = data["patterns"][benchmark_id]["input"]
            test_filter = data["filters"][f"size_{n}"]["cross"]

        total_seconds = 0

        for i in range(100):
            start = time.perf_counter()
            mac(test_pattern, test_filter)
            end = time.perf_counter()

            total_seconds += end - start

        average_ms = total_seconds / 100 * 1000

        print(f"{n}x{n} | N²={n*n} | 평균 MAC 시간: {average_ms:.6f} ms")

    # 보너스 기능 확인: 5x5 패턴 자동 생성
    print("\n보너스 확인: 5x5 패턴 자동 생성")

    for shape in ("Cross", "X"):
        print(f"{shape} 패턴:")

        for row in make_pattern(5, shape):
            print(row)


# 실행할 모드 선택
print("Mini NPU Simulator")
print("1. 사용자 직접 입력")
print("2. JSON 자동 분석")

mode = input("모드를 선택하세요 (1 또는 2): ").strip()

if mode == "1":
    run_manual_mode()
elif mode == "2":
    run_json_mode()
else:
    print("오류: 1 또는 2를 입력하세요.")
