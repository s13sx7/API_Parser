import argparse
import json
from datetime import datetime, timedelta
from tabulate import tabulate


def avg_rep(json_name: str, storage: dict, **kwargs) ->None:
    try:
        data = json.loads(json_name)

        if kwargs.get("date") != None:
            timestamp = data.get("@timestamp")
            log_time = datetime.fromisoformat(timestamp)
            log_date = log_time.date().isoformat()
            if log_date != kwargs["date"]:
                return
       
        url_name = data[kwargs["search"]] #what we search
        
        if storage.get(url_name) != None:
            storage[url_name][0]+=1
            storage[url_name][1] += float(data[kwargs["rp"]]) #respnse time
        else:
            storage[data[kwargs["search"]]] = [1, float(data[kwargs["rp"]])]
    
    except json.JSONDecodeError:
        print("decode error")
  

def json_parser(path: str, **kwargs) -> dict:
    if not hasattr(json_parser, "final_data"):
        json_parser.final_data: dict[str, list[int, float]] = {}
    try:
        with open(path, "r") as file:
            match kwargs.get("report"):
                case "average":
                    for row in file:
                        if not row:
                            continue
                        row = row.strip()
                        avg_rep(row, storage=json_parser.final_data, **kwargs)
    except FileNotFoundError:
        print("file not found")
    return json_parser.final_data

def print_table(data: dict[str, list[int, str]], report: str) -> None:
    headers = ["handler", "total", report]
    format_data: list[tuple[str, int, float]] = []
    for handler, (count, total) in data.items():
        avg_time = total / count if count > 0 else 0
    
        format_data.append((
            handler,
            count,
            f"{avg_time:.3f}"
        ))
    format_data.sort(key=lambda x: x[1], reverse=True)
    print(tabulate(format_data, headers=headers, tablefmt="github"))



def main():
    pars = argparse.ArgumentParser()
    pars.add_argument("--file", required=True, nargs='+')
    pars.add_argument("--report", required=True)
    pars.add_argument("--date", required=False, default=None)
    args = pars.parse_args()
    data = dict()
    for file_p in args.file:
            data.update(json_parser(file_p, search="url", rp="response_time", date = args.date, report=args.report))
    #trash = json_parser("../tests/stuff/test_example1.log",search="http_user_agent",rp="response_time", date = "2025-06-22", report="average")


    print_table(data, args.report)
    #print_table(trash, args.report)
if __name__ == "__main__":
    main()
