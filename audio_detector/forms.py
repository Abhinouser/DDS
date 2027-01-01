from django import forms
MAX_AUDIO_SIZE = 10 * 1024 * 1024
class AudioUploadForm(forms.Form):
    audio = forms.FileField(widget=forms.ClearableFileInput(attrs={"accept":"audio/wav,audio/mpeg,.wav,.mp3"}))
    def clean_audio(self):
        f = self.cleaned_data["audio"]
        if f.size > MAX_AUDIO_SIZE: raise forms.ValidationError("Audio file must be 10 MB or smaller.")
        ext = f.name.rsplit(".", 1)[-1].lower() if "." in f.name else ""
        if ext not in {"wav", "mp3"}: raise forms.ValidationError("Upload a WAV or MP3 audio recording.")
        if f.content_type not in {"audio/wav", "audio/x-wav", "audio/mpeg", "audio/mp3", "application/octet-stream"}: raise forms.ValidationError("The uploaded file does not look like supported audio.")
        return f
