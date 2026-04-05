import os
def parse_prompts():
    prompts = {}
    cur_dir = os.path.dirname(__file__)
    files = os.listdir(cur_dir)
    for file in files:
        if file.split('.')[-1] == 'md':
            with open(cur_dir + '/'+ file, 'r' , encoding='utf-8') as f:
                data = f.read().strip()
                prompts[file.split('.')[0]] = data
    return prompts