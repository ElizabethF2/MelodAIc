import os, json, webbrowser

filename = 'config.json'

def reload():
  global CONFIG
  with open(filename, 'r') as f: CONFIG = json.loads(f.read())

def edit():
  if 'EDITOR' in os.environ:
    os.system(os.environ['EDITOR'] + ' ' + filename)
  else:
    webbrowser.open(filename)

reload()
