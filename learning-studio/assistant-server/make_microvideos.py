"""Regenerate the original, captioned (silent) 32s clips with Pillow and ffmpeg."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import tempfile, subprocess, textwrap
OUT=Path(__file__).with_name('microvideos'); OUT.mkdir(exist_ok=True)
S={
'digital-logic':('Digital logic', [('AND is a two-switch rule','Both switches must be ON to turn on the light.','A = 1     B = 1     →     Y = 1'),('One switch is off','If either input is zero, the AND output is zero.','A = 1     B = 0     →     Y = 0'),('NAND flips AND','NAND is the opposite of AND.','AND = 1     →     NAND = 0'),('Try it yourself','If both inputs are zero, what is the AND output?','A = 0     B = 0     →     Y = ?')]),
'ohm-law':('Ohm law', [('Voltage, current, resistance','Voltage pushes charge; resistance limits current.','I = V / R'),('Work through an example','Divide 6 volts by 2,000 ohms.','6 / 2000 = 0.003 A'),('Convert to milliamps','One ampere equals 1,000 milliamperes.','0.003 A × 1000 = 3 mA'),('Try it yourself','What happens to current if resistance doubles and voltage stays fixed?','I = V / R')]),
'gpio':('GPIO', [('A pin can read or drive','GPIO means general-purpose input/output.','Microcontroller  ↔  outside circuit'),('Input reads a signal','A button can change the voltage the pin senses.','Button  →  INPUT'),('Output drives a signal','The pin controls a suitably connected LED.','OUTPUT  →  resistor + LED'),('Try it yourself','Which direction is needed to read a switch?','Switch  →  ?')]),
'binary':('Binary', [('Each bit has a place value','Moving left doubles the value of each position.','8       4       2       1'),('Turn places on or off','A one includes the value. A zero skips it.','1       0       1       1'),('Add the selected values','Binary 1011 represents eight plus two plus one.','8 + 2 + 1 = 11'),('Try it yourself','Which places make decimal ten?','8       4       2       1')]),
'frequency':('Frequency', [('Period means time per cycle','A cycle is one complete repetition.','T = seconds per cycle'),('Frequency counts cycles per second','Frequency is measured in hertz (Hz).','f = 1 / T'),('Work through an example','A period of 0.5 seconds gives two cycles per second.','1 / 0.5 = 2 Hz'),('Try it yourself','If each cycle takes a quarter second, how many fit in one second?','f = 1 / 0.25')])}
fontdir=Path('/usr/share/fonts/truetype/dejavu')
def font(size,bold=False):return ImageFont.truetype(str(fontdir/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),size)
for slug,(title,scenes) in S.items():
 with tempfile.TemporaryDirectory() as tmp:
  tmp=Path(tmp); lines=[]
  for i,(head,body,diagram) in enumerate(scenes):
   im=Image.new('RGB',(960,540),'#10192b'); d=ImageDraw.Draw(im)
   d.text((44,30),'HUMANOVA  /  VISUAL RESCUE',font=font(20,True),fill='#7ce6d7');d.text((44,75),title,font=font(26),fill='#b6c9e3');d.text((44,125),head,font=font(41,True),fill='#f3e2b1')
   d.multiline_text((44,200),'\n'.join(textwrap.wrap(body,44)),font=font(29),fill='#edf2fa',spacing=8)
   d.rounded_rectangle((44,330,916,440),radius=18,fill='#223853',outline='#68c9ee',width=2)
   fs=font(31,True); d.text((480,385),diagram,font=fs,fill='#a5e7ff',anchor='mm')
   for j in range(4):d.rounded_rectangle((44+j*222,490,250+j*222,500),radius=4,fill='#79e5cf' if j<=i else '#344965')
   path=tmp/f'{i}.png'; im.save(path);lines.extend([f"file '{path}'",'duration 8'])
  lines.append(f"file '{path}'");(tmp/'list.txt').write_text('\n'.join(lines))
  subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(tmp/'list.txt'),'-t','32','-r','15','-c:v','libx264','-preset','ultrafast','-crf','26','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/(slug+'.mp4'))],check=True)
