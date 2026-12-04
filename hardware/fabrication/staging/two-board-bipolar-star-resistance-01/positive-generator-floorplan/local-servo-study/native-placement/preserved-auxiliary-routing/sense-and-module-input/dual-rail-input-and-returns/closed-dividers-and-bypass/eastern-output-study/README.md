# Eastern +12 V output study

The trial places E_Q5 at (114, 178.5) and E_Q6 at (113, 171.5) mm on the back face. The native board adds 49 local zones and 60 plated transfers. The screen uses real pad shapes, retained same-net metal, 0.60/0.30 mm transfer geometry and a 0.20 mm morphological opening of the prospective zone polygons. The module connector and regulator stay fixed.

| Mesh pitch | Regulator to E_Q5 | Shared sources | E_Q6 to connector | Total |
| --- | ---: | ---: | ---: | ---: |
| 0.25 mm | 0.157 mΩ | 0.208 mΩ | 2.770 mΩ | 3.135 mΩ |
| 0.15 mm | 0.133 mΩ | 0.177 mΩ | 2.697 mΩ | 3.008 mΩ |
| 0.10 mm | 0.129 mΩ | 0.179 mΩ | 2.660 mΩ | 2.968 mΩ |

The connector leg exceeds the 1 mΩ budget for the complete path. The candidate was rejected before whole-board refill or thermal qualification. The reversible patch targets the paired-disconnect board named in its header. The exact input and result hashes are in patch.json.
