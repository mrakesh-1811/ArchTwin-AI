from pathlib import Path
import ast, shutil
root=Path(__file__).resolve().parent
app=root/'app.py'; s=app.read_text(encoding='utf-8')
for name in ['generate_all_floors.py','layout_comparison.py']: ast.parse((root/name).read_text(encoding='utf-8'))
if '"3D Layout Comparison",' not in s:
    marker='"Building Overview",'; assert marker in s
    s=s.replace(marker,marker+'\n        "3D Layout Comparison",',1)
if 'elif page == "3D Layout Comparison":' not in s:
    marker='elif page == "Floor Explorer":'; assert marker in s
    s=s.replace(marker,'elif page == "3D Layout Comparison":\n    from layout_comparison import layout_comparison\n    layout_comparison()\n\n'+marker,1)
ast.parse(s)
backup=root/'app_backup_before_all_floors.py'
if not backup.exists(): shutil.copy2(app,backup)
app.write_text(s,encoding='utf-8')
print('All-floor comparison installed. Existing app backed up.')
