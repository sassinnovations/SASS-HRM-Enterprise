"""Explicit opt-in live provider probes. Uses only synthetic content, no HR records.
Default mode checks configuration only. Do not enter credentials into chat or logs.
"""
import argparse, asyncio, os, sys
from pathlib import Path
from email.utils import parseaddr
from urllib.parse import urlsplit
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'server'))
load_dotenv(ROOT/'server'/'.env')
from identity_mail import identity_mail_config,identity_mail_is_configured,send_identity_email

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ai',action='store_true');p.add_argument('--smtp',action='store_true');args=p.parse_args()
 ai=bool(os.getenv('AI_API_KEY','').strip() and os.getenv('AI_COPILOT_GENERATION')=='1')
 smtp=identity_mail_is_configured();print('AI configured:',ai,'SMTP configured:',smtp)
 if not (args.ai or args.smtp):
  print('CONFIGURATION ONLY: no network request or email sent.');return 2
 failures=0
 if args.ai:
  url=urlsplit(os.getenv('AI_BASE_URL','https://api.openai.com/v1'))
  if not ai or url.scheme!='https' or not url.hostname or url.username or url.password or url.query or url.fragment:
   print('BLOCKED: AI configuration or HTTPS provider URL invalid');failures+=1
  elif input('Send a synthetic prompt to the configured AI provider? Type YES: ')!='YES':
   print('SKIPPED: AI not tested');failures+=1
  else:
   try:
    from ai_copilot import generate_with_evidence
    answer=asyncio.run(generate_with_evidence('What is 2 plus 2? Reply with a short answer.',[],allow_general=True))
    if not answer: raise RuntimeError('empty provider answer')
    print('PASS: configured AI generation returned text (not a full answer-quality test).')
   except Exception as exc: print('FAIL: AI request:',type(exc).__name__);failures+=1
 if args.smtp:
  if not smtp: print('BLOCKED: SMTP configuration missing');failures+=1
  else:
   address=input('Your authorized test inbox email: ').strip()
   if not address or parseaddr(address)[1]!=address or '@' not in address or '\n' in address or '\r' in address:
    print('BLOCKED: Invalid test inbox');failures+=1
   elif input('Send ONE synthetic test email to that inbox? Type YES: ')!='YES':
    print('SKIPPED: SMTP not tested');failures+=1
   else:
    try:
     send_identity_email(identity_mail_config(),address,'SASS HRM verification test','Synthetic SMTP test. No employee information included.')
     print('PASS: SMTP server accepted the message. Confirm receipt in your inbox; delivery is not yet verified.')
    except Exception as exc: print('FAIL: SMTP delivery:',type(exc).__name__);failures+=1
 return 1 if failures else 0
if __name__=='__main__':raise SystemExit(main())
