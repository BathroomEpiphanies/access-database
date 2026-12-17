import sys
import argparse
import datetime
from dateutil import parser
from itertools import product


argparser = argparse.ArgumentParser(description="""Generate access tickets.""")
argparser.add_argument('--group-ids',    required=True, nargs='+')
argparser.add_argument('--door-ids',     required=True, nargs='+')
argparser.add_argument('--begin-date',   required=True)
argparser.add_argument('--end-date',     required=True)
argparser.add_argument('--begin-time',   required=True)
argparser.add_argument('--end-time',     required=True)
argparser.add_argument('--require-pin',  action='store_true')
argparser.add_argument('--days-of-week', required=True, type=int, nargs='+')
args = argparser.parse_args()


begin_date = parser.parse(args.begin_date)
end_date = parser.parse(args.end_date)
require_pin = 'true' if args.require_pin else 'false'


days = (end_date-begin_date).days
begin_time = parser.parse(f'{begin_date.strftime("%Y-%m-%d")} {args.begin_time} CET')
end_time = parser.parse(f'{begin_date.strftime("%Y-%m-%d")} {args.end_time} CET')
intervals = [
    (
        begin_time+datetime.timedelta(days=n),
        end_time+datetime.timedelta(days=n)
    )
    for n in range(days+1)
]

print(' BEGIN TRANSACTION;')
for door_id, group_id,(begin_time,end_time) in product(args.door_ids, args.group_ids, intervals):
    if begin_time.weekday() not in args.days_of_week:
        continue
    begin_stamp = int(begin_time.timestamp())
    end_stamp = int(end_time.timestamp())
    print(f'{begin_time.strftime("%a %Y-%m-%d %H:%M %z")} ({begin_stamp}) -> {end_time.strftime("%a %Y-%m-%d %H:%M %z")} ({end_stamp})', file=sys.stderr)
    print(f'  INSERT INTO Tickets (group_id,door_id,begin,end,require_pin) VALUES ({group_id},{door_id},{begin_stamp},{end_stamp},"{require_pin}");')
print(' COMMIT;')
