import pytest
import main
import config


def test_정상데이터():
    행들 = [
        {"날짜": "2026-03-03", "과목": "수학", "시간": "67"}
    ]

    남김, 버림 = main.정제(행들, config.설정())

    assert 남김 == [("2026-03-03", "수학", 67)]
    assert sum(버림.values()) == 0


    
def test_빈수치제외():
    행들 = [
        {"날짜": "2026-03-02", "과목": "물리", "시간": ""}
    ]

    남김, 버림 = main.정제(행들, config.설정())

    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


def test_경계값():
    행들 = [
        {"날짜": "2026-03-03", "과목": "수학", "시간": "-1"},
        {"날짜": "2026-03-03", "과목": "수학", "시간": "0"},
        {"날짜": "2026-03-03", "과목": "수학", "시간": "600"},
        {"날짜": "2026-03-03", "과목": "수학", "시간": "601"}
    ]

    남김, 버림 = main.정제(행들, config.설정())

    assert [값 for 날짜, 분류, 값 in 남김] == [0, 600]
    assert 버림["범위 밖"] == 2


def test_과목명통일():
    행들 = [
        {"날짜": "2026-03-03", "과목": "영 어", "시간": "81"},
        {"날짜": "2026-03-04", "과목": "영어", "시간": "238"},
        {"날짜": "2026-03-04", "과목": "English", "시간": "239"}
    ]

    남김, 버림 = main.정제(행들, config.설정())

    assert [분류 for 날짜, 분류, 값 in 남김] == ["영어", "영어", "영어"]
    assert [값 for 날짜, 분류, 값 in 남김] == [81, 238, 239]
    assert sum(버림.values()) == 0


def test_없는파일(tmp_path):
    경로 = tmp_path / "없는파일.csv"

    with pytest.raises(FileNotFoundError):
        main.읽기(경로)

def test_CSV내보내기(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    남김 = [
        ("2026-03-03", "수학", 100),
        ("2026-03-04", "수학", 200),
        ("2026-03-05", "영어", 50)
    ]

    main.CSV_내보내기(남김, config.설정("공부시간"))

    파일 = tmp_path / "공부시간_분석결과.csv"

    assert 파일.exists()

    내용 = 파일.read_text(encoding="utf-8-sig").splitlines()

    assert 내용 == [
        "과목,합계(분),건수,최댓값(분)",
        "수학,300,2,200",
        "영어,50,1,50"
    ]