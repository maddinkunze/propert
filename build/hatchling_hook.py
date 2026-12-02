from subprocess import check_output as call_command
from pathlib import Path
from hatchling.metadata.plugin.interface import MetadataHookInterface


class CustomMetadataHook(MetadataHookInterface):
    def update(self, metadata):
        self._replace_relative_icon_url_in_readme(metadata)

    def _replace_relative_icon_url_in_readme(self, metadata):
        try:
            version_ref = call_command(["git", "rev-parse", "HEAD^{commit}"], text=True).strip()
        except:
            version_ref = "main"
            print("Warning: Could not determine git reference (i.e. commit hash) for pinning the relative icon url in the readme; falling back to 'main'")

        uri_origin = "docs/img/icon.svg"
        url_replace = f"https://raw.githubusercontent.com/maddinkunze/propert/{version_ref}/{uri_origin}"
        
        readme_path = Path(self.root) / "README.md"
        readme_original = readme_path.read_text(encoding="utf-8")
        readme_substituted = readme_original.replace(
            f'src="{uri_origin}"',
            f'src="{url_replace}"'
        )

        metadata["readme"] = {
            "content-type": "text/markdown",
            "text": readme_substituted
        }
