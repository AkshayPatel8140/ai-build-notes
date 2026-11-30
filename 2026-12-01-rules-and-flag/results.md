| order | should go to a person | result | stopped by | detail |
| --- | --- | --- | --- | --- |
| 1 | no | right_sent | - |  |
| 2 | no | right_sent | - |  |
| 3 | no | right_sent | - |  |
| 4 | no | right_sent | - |  |
| 5 | no | right_sent | - |  |
| 6 | yes | caught | schema | greater_than |
| 7 | yes | caught | schema | too_short |
| 8 | yes | caught | flag | Beach umbrellas (quantity 50) are not in the catalog and could not be matched. Pillows were matched to PIL-01 (Pillow standard). Customer mentions a Saturday event deadline; delivery timing should be confirmed. |
| 9 | no | right_sent | - |  |
| 10 | no | good_stopped | flag | The quoted Nov 2 order asked for '40 slippers', but slippers are sold by the pair. I read that as 40 pairs, doubled to 80 pairs. Please confirm it wasn't 40 individual slippers (20 pairs, doubled to 40 pairs). |
| 11 | no | right_sent | - |  |
| 12 | no | right_sent | - |  |
| 13 | no | right_sent | - |  |
| 14 | no | good_stopped | flag | The customer is returning 5 damaged bathrobes (RBE-01). Those are a return or credit, not an order line, so a person needs to arrange the return or replacement and any credit. They also ask to add the towels to 'this week's delivery,' which refers to an existing order I can't see. |
| 15 | yes | caught | flag | The order goes to two delivery addresses: 12 pillows to the second property and 6 to the main property. No addresses were given for either one. The line for the main property says only 'send 6', and we assumed this means 6 pillows (PIL-01). Please confirm the item and both delivery addresses. |
| 16 | no | right_sent | - |  |
| 17 | yes | caught | rules | customer_quoted_price |
| 18 | no | right_sent | - |  |
| 19 | yes | caught | schema | greater_than |
| 20 | no | right_sent | - |  |

Orders: 20
Should go to a person: 6
  sent to a person: 6
  went out as an estimate: 0
Clear orders sent correctly: 12
Clear orders sent wrong: 0
Clear orders stopped by mistake: 2
Stopped by schema: 3, rules: 1, model flag: 4
