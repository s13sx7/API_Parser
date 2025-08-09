from src.main import json_parser, avg_rep
from unittest.mock import patch, mock_open
import argparse
import json
import pytest

def test_main():
    json_parser.final_data = {}
    data = json_parser("./tests/stuff/test_example1.log", search="http_user_agent",rp="response_time", date = "2025-06-22", report="average")
    assert data.get("Andrey")[0] == 8

def test_file_not_found(capsys):
    json_parser.final_data = {}
    with patch("builtins.open", side_effect=FileNotFoundError):
        result = json_parser("n./tests/stuff/test_no", search="http_user_agent",rp="response_time", date = "2025-06-22", report="average")
        captured = capsys.readouterr()
        assert "file not found" in captured.out        
        assert result == {}

def test_json_decode_error(capsys):
    json_parser.final_data = {}
    with patch('json.loads', side_effect=json.JSONDecodeError("Expecting value", "", 0)):
        storage = {}
        
        avg_rep("invalid json", storage)
        
        captured = capsys.readouterr()
        assert "decode error" in captured.out.lower()
        
        assert storage == {}

class TestArgParse:
    @pytest.fixture(autouse=True)
    def setup(self):
        """Сбрасывает состояние перед каждым тестом"""
        if hasattr(json_parser, 'final_data'):
            json_parser.final_data = {}
    
    def test_required_args(self):
        with patch('sys.argv', ['script.py', '--file', 'file1.log', '--report', 'average']):
            pars = argparse.ArgumentParser()
            pars.add_argument("--file", required=True, nargs='+')
            pars.add_argument("--report", required=True)
            pars.add_argument("--date", required=False, default=None)
            args = pars.parse_args()
            
            assert args.file == ['file1.log']
            assert args.report == 'average'
            assert args.date is None

    def test_with_date(self):
        with patch('sys.argv', ['script.py', '--file', 'file1.log', '--report', 'average', '--date', '2023-01-01']):
            pars = argparse.ArgumentParser()
            pars.add_argument("--file", required=True, nargs='+')
            pars.add_argument("--report", required=True)
            pars.add_argument("--date", required=False, default=None)
            args = pars.parse_args()
            
            assert args.date == '2023-01-01'

    def test_multiple_files(self):
        with patch('sys.argv', ['script.py', '--file', 'file1.log', 'file2.log', '--report', 'average']):
            pars = argparse.ArgumentParser()
            pars.add_argument("--file", required=True, nargs='+')
            pars.add_argument("--report", required=True)  
            pars.add_argument("--date", required=False, default=None)  
            args = pars.parse_args()
            
            assert args.file == ['file1.log', 'file2.log']
            assert args.report == 'average'
            assert args.date is None

class TestFileProcessing:
    @pytest.fixture(autouse=True)
    def setup(self):
        """Сбрасывает состояние перед каждым тестом"""
        if hasattr(json_parser, 'final_data'):
            json_parser.final_data = {}

    @patch('builtins.open', new_callable=mock_open, read_data=json.dumps({
        "@timestamp": "2023-01-01T00:00:00",
        "url": "example.com",
        "response_time": 0.5
    }))
    def test_single_file_processing(self, mock_file):
        args = argparse.Namespace(
            file=["./tests/stuff/test.log"],
            report='average',
            date=None
        )
        
        data = {}
        for file_p in args.file:
            data = json_parser(
                file_p,
                search="url",
                rp="response_time",
                date=args.date,
                report=args.report
            )
        
        assert 'example.com' in data
        assert data['example.com'] == [1, 0.5]

    @patch('builtins.open', side_effect=[
        mock_open(read_data=json.dumps({
            "@timestamp": "2023-01-01T00:00:00",
            "url": "example.com",
            "response_time": 0.5
        })).return_value,
        mock_open(read_data=json.dumps({
            "@timestamp": "2023-01-01T01:00:00",
            "url": "example.com",
            "response_time": 0.3
        })).return_value
    ])
    def test_multiple_files_processing(self, mock_file):
        """Тест обработки нескольких файлов"""
        args = argparse.Namespace(
            file=['file1.log', 'file2.log'],
            report='average',
            date=None
        )
        
        data = {}
        for file_p in args.file:
          data = json_parser(
                file_p,
                search="url",
                rp="response_time",
                date=args.date,
                report=args.report
            )
        
        assert 'example.com' in data
        assert data['example.com'] == [2, 0.8] 

    @patch('builtins.open', new_callable=mock_open, read_data='invalid json')
    def test_invalid_json(self, mock_file, capsys):
        """Тест обработки невалидного JSON"""
        args = argparse.Namespace(
            file=['invalid.log'],
            report='average',
            date=None
        )
        
        data = {}
        for file_p in args.file:
            data.update(json_parser(
                file_p,
                search="url",
                rp="response_time",
                date=args.date,
                report=args.report
            ))
        
        captured = capsys.readouterr()
        assert "decode error" in captured.out.lower()
        assert data == {}

    @patch('builtins.open', side_effect=FileNotFoundError)
    def test_file_not_found(self, mock_file, capsys):
        """Тест обработки отсутствующего файла"""
        args = argparse.Namespace(
            file=['missing.log'],
            report='average',
            date=None
        )
        
        data = {}
        for file_p in args.file:
            data.update(json_parser(
                file_p,
                search="url",
                rp="response_time",
                date=args.date,
                report=args.report
            ))
        
        captured = capsys.readouterr()
        assert "file not found" in captured.out.lower()
        assert data == {}
    @patch('builtins.open', new_callable=mock_open, read_data=json.dumps({
        "@timestamp": "2023-01-01T00:00:00",
        "url": "example.com",
        "response_time": 0.5
    }))
    def test_date_filter(self, mock_file):
        """Тест фильтрации по дате"""
        args = argparse.Namespace(
            file=['test.log'],
            report='average',
            date='2023-01-01'
        )
        
        data = {}
        for file_p in args.file:
            data.update(json_parser(
                file_p,
                search="url",
                rp="response_time",
                date=args.date,
                report=args.report
            ))
        
        assert 'example.com' in data

    @patch('builtins.open', new_callable=mock_open, read_data=json.dumps({
        "@timestamp": "2023-01-02T00:00:00", 
        "url": "example.com",
        "response_time": 0.5
    }))
    def test_date_filter_no_match(self, mock_file):
        """Тест когда дата не совпадает"""
        args = argparse.Namespace(
            file=['test.log'],
            report='average',
            date='2023-01-01'  
        )
        
        data = {}
        for file_p in args.file:
            data.update(json_parser(
                file_p,
                search="url",
                rp="response_time",
                date=args.date,
                report=args.report
            ))
        
        assert data == {}  