from urllib.parse import urlsplit
from django import forms
class URLForm(forms.Form):
    url = forms.CharField(max_length=2048, widget=forms.URLInput(attrs={"placeholder":"https://example.com", "autocomplete":"off"}))
    def clean_url(self):
        value = self.cleaned_data["url"].strip()
        parts = urlsplit(value)
        if parts.scheme not in {"http", "https"} or not parts.hostname:
            raise forms.ValidationError("Enter a complete http:// or https:// URL.")
        try: parts.port
        except ValueError as exc: raise forms.ValidationError("Enter a valid URL port.") from exc
        if any(ord(c) < 32 for c in value): raise forms.ValidationError("URL contains invalid characters.")
        return value
