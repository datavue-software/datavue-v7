class CSSRenderer:

    @classmethod
    def return_css_as_text(cls, css_file_path):
        with open(css_file_path, 'r') as f:
            css_script = f.read()

        print(css_script)
        return css_script

