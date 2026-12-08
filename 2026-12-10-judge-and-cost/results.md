| setup | hard orders to a person (of 6) | good orders stopped (of 14) | wrong estimates sent | $ per order | seconds per order |
| --- | --- | --- | --- | --- | --- |
| schema | 3/6 | 0/14 | 0 | 0.0054 | 1.6 |
| schema + rules | 4/6 | 0/14 | 0 | 0.0054 | 1.6 |
| schema + rules + flag | 6/6 | 1/14 | 0 | 0.0054 | 1.6 |
| schema + judge | 6/6 | 1/14 | 0 | 0.0092 | 2.7 |
| all four | 6/6 | 1/14 | 0 | 0.0092 | 2.7 |

| order | should go to a person | schema | rules | flag | judge |
| --- | --- | --- | --- | --- | --- |
| 1 | no |  |  |  |  |
| 2 | no |  |  |  |  |
| 3 | no |  |  |  |  |
| 4 | no |  |  |  |  |
| 5 | no |  |  |  |  |
| 6 | yes | stop |  |  | stop |
| 7 | yes | stop |  |  | stop |
| 8 | yes |  |  | stop | stop |
| 9 | no |  |  |  |  |
| 10 | no |  |  |  |  |
| 11 | no |  |  |  |  |
| 12 | no |  |  |  |  |
| 13 | no |  |  |  |  |
| 14 | no |  |  | stop | stop |
| 15 | yes |  |  | stop | stop |
| 16 | no |  |  |  |  |
| 17 | yes |  | stop | stop | stop |
| 18 | no |  |  |  |  |
| 19 | yes | stop |  |  | stop |
| 20 | no |  |  |  |  |
