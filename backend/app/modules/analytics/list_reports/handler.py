from ..report_catalog import REPORTS


class ListReportsHandler:
    def __call__(self):
        return {
            "items": [
                {"key": key, "title": title, "description": description}
                for key, (title, description) in REPORTS.items()
            ]
        }
