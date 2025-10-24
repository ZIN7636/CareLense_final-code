# 필요한 라이브러리 불러오기
import os  # 디렉토리 및 파일 경로 관련 작업을 위해 사용
import csv  # csv 파일 읽기용
import glob  # 파일 경로 패턴 매칭을 위해 사용
import argparse  # 명령행 인자 처리용
import pandas as pd  # 데이터프레임 처리용
from datetime import datetime  # 날짜/시간 파싱
from tsfresh import extract_features  # 시계열 특징 추출용 라이브러리

# 명령행 인자를 설정 (input dir와 output dir)
parser = argparse.ArgumentParser(description="Script extract features from patient activity files.")

parser.add_argument("-i", "--input-dir", type=str, required=True, help="원본 CSV 파일이 저장된 입력 디렉토리")
parser.add_argument("-o", "--output-dir", type=str, required=True, help="특징 추출 CSV 파일을 저장할 출력 디렉토리")

# CSV 파일을 읽어오는 함수 정의
def read_activity_file(filepath, patient_id):
    data = []
    with open(filepath) as f:
        csv_reader = csv.reader(f, delimiter=";")  # 구분자는 세미콜론
        next(csv_reader)  # 헤더 건너뛰기
        for line in csv_reader:
            # line[0]: 날짜/시간, line[1]: 가속도 값 (스페이스로 나눈 첫번째 값만 int로 변환)
            data.append([
                datetime.strptime(line[0], "%m-%d-%Y %H:%M").timestamp(),  # 시간 문자열을 timestamp로 변환
                int(line[1].split(" ")[0])
            ])
    data = pd.DataFrame(data, columns=["TIME", "ACC"])  # 데이터프레임으로 변환
    data["ID"] = patient_id  # ID 열 추가
    return data

# 메인 코드 실행 부분
if __name__ == "__main__":
    args = parser.parse_args()  # 명령행 인자 파싱
    
    input_dir = args.input_dir  # 입력 디렉토리
    output_dir = args.output_dir  # 출력 디렉토리
    
    # 출력 디렉토리가 없으면 생성
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 입력 디렉토리의 모든 CSV 파일에 대해 반복
    for filepath in glob.glob(os.path.join(input_dir, "*.csv")):
        print("Reading %s" % filepath)
        patient_id = os.path.splitext(os.path.basename(filepath))[0]  # 파일 이름에서 환자 ID 추출
        feature_filepath = os.path.join(output_dir, "%s_features.csv" % patient_id)  # 출력 파일 경로 생성
        
        # 이미 특징 추출 파일이 있으면 스킵
        if os.path.exists(feature_filepath):
            print("Skipped...")
            continue
        
        # CSV 파일 읽기
        data = read_activity_file(filepath, patient_id)
        
        # tsfresh로 특징 추출
        features = extract_features(
            data,
            column_id="ID",        # 환자 ID 컬럼
            column_value="ACC",    # 특징 추출 대상 값
            column_sort="TIME",    # 시간순 정렬 컬럼
            n_jobs=0,              # 멀티프로세싱 사용 안 함
            show_warnings=False    # 경고 메시지 숨김
        )
        
        # 특징 CSV 파일로 저장
        features.to_csv(feature_filepath, index=False, sep=";")

        
        data = read_activity_file(filepath, patient_id)
        features = extract_features(data, column_id="ID", column_value="ACC", column_sort="TIME", n_jobs=0, show_warnings=False)
        features.to_csv(feature_filepath, index=False, sep=";")  
