from jinja2 import Template

def format_report(template_file, data):
    with open(template_file) as file:
        template = Template(file.read())
        return template.render(data=data)