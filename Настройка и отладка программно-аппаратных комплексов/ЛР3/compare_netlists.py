from pathlib import Path
import re
p=Path(__file__).resolve().parent/'A4_Amplifier'
for fn in ['A4_Amplifier_before_wiring.net','A4_Amplifier.net']:
    s=(p/fn).read_text()
    print('\n'+fn)
    for b in re.findall(r'\(net\s+\(code.*?(?=\n\t\t\(net|\n\t\)\n\))',s,re.S):
        name=re.search(r'\(name "([^"]+)"',b).group(1)
        nodes=re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"',b)
        print(name,sorted(nodes))
