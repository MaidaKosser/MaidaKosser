"""Build the profile README using real images and ordinary, editable HTML."""
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def link(url, label):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


def image(path, label, width):
    return f'<img src="{escape(path)}" alt="{escape(label, quote=True)}" width="{width}" />'


def build_profile(profile):
    photo = image(profile['photo']['path'], 'Maida Kosser', 120)
    blocks = [
        '<!-- Edit profile.json, then run python scripts/render.py. -->',
        '<p align="right">' + photo + '</p>',
        '<h1>Hi, I’m Maida.</h1>',
        '<p><strong>MERN stack developer &middot; React Native &middot; SQA</strong></p>',
        '<p>I’m a Software Engineering graduate from GIFT University with a CGPA of <strong>3.7 / 4.00</strong>. '
        'I build web and mobile applications with React, Node.js, NestJS and React Native. '
        'I enjoy working on the details: a screen that feels easy to use, an API that works reliably, '
        'and documentation that helps someone understand the project.</p>',
        '<p>Alongside development, I work on software testing, test cases and technical documentation. '
        'I’ve also used WordPress, InVideo and Streamlit in my work.</p>',
        '<h2>Tools I work with</h2>',
    ]
    names = ['React', 'React Native', 'JavaScript', 'TypeScript', 'Node.js', 'NestJS',
             'MongoDB', 'Firebase', 'WordPress', 'Git', 'Postman', 'Streamlit']
    icons = []
    for name in names:
        key = ''.join(c for c in name.lower() if c.isalnum())
        path = f'assets/icons/{key}.png'
        if (ROOT / path).exists():
            icons.append(image(path, name, 36))
    blocks.append('<p>' + ' &nbsp; '.join(icons) + '</p>')
    blocks.extend([
        '<p><strong>Development:</strong> MERN stack, React Native, NestJS, TypeScript, REST APIs and GraphQL.<br />'
        '<strong>Data &amp; deployment:</strong> MongoDB, MySQL, Firebase, Vercel and Streamlit.<br />'
        '<strong>Other work:</strong> SQA, test-case design, technical documentation, WordPress and InVideo.</p>',
        '<h2>Selected projects</h2>',
    ])
    for item in profile['projects']:
        stack = item['stack'].replace(chr(194), '').replace(' / ', ' &middot; ')
        blocks.extend([
            '<h3>' + link(item['url'], item['title']) + '</h3>',
            '<p>' + escape(item.get('details', item['description'])) + '<br /><sub>' + escape(stack) + '</sub></p>',
        ])
    blocks.extend([
        '<p>' + link('https://github.com/MaidaKosser?tab=repositories', 'More projects on GitHub') + '</p>',
        '<h2>Experience</h2>',
        '<ul>' + ''.join('<li><strong>' + link(x['url'], x['title']) + '</strong> — ' +
                        escape(x['role']) + ' <sub>(' + escape(x['period']) + ')</sub></li>'
                        for x in profile['internships']) + '</ul>',
        '<h2>Certificates</h2>',
        '<p>A few things I’ve studied alongside my degree and project work.</p>',
        '<ul>' + ''.join('<li>' + link(x['url'], x['title']) + ' <sub>— ' + escape(x['platform']) + '</sub></li>'
                        for x in profile['certificates']) + '</ul>',
    ])
    previews = []
    for item in profile['certificates']:
        path = item.get('image', '')
        if path and (ROOT / path).is_file():
            previews.append('<p><a href="' + escape(item['url'], quote=True) + '">' +
                            image(path, item['title'], 220) + '</a></p>')
    blocks.append('<details><summary>View original certificates</summary>' + ''.join(previews) + '</details>')
    blocks.extend([
        '<h2>On GitHub</h2>',
        '<p>I work with ' + link('https://github.com/Solar-IQ', 'Solar-IQ') +
        ' and share my projects here. My achievements include ' +
        link('https://github.com/MaidaKosser?achievement=pull-shark&tab=achievements', 'Pull Shark') + ' and ' +
        link('https://github.com/MaidaKosser?achievement=yolo&tab=achievements', 'YOLO') + '.</p>',
        '<h2>Let’s connect</h2>',
    ])
    socials = []
    for item in profile['socials']:
        path = 'assets/icons/' + item['title'].lower() + '.png'
        socials.append('<a href="' + escape(item['url'], quote=True) + '">' +
                       image(path, item['title'], 36) + '</a>')
    blocks.append('<p>' + ' &nbsp; '.join(socials) + '</p>')
    blocks.append('<p>' + link('mailto:maidakosser01@gmail.com', 'maidakosser01@gmail.com') + '</p>')
    blocks.append('<hr />\n<p align="center"><sub>Designed by Maida Kosser</sub></p>')
    return '\n\n'.join(blocks) + '\n'


def main():
    profile = json.loads((ROOT / 'profile.json').read_text(encoding='utf-8'))
    body = build_profile(profile)
    for name in ['README.md', 'README-dark.md', 'README-light.md']:
        (ROOT / name).write_text(body, encoding='utf-8')
    from export_preview import write_previews
    write_previews(body)
    print('Built a text-first profile with original photo, icons and real certificates.')


if __name__ == '__main__':
    main()
