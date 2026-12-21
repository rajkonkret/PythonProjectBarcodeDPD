from abc import ABC, abstractmethod


class CarrierProvider(ABC):
    id: str
    display_name: str

    @abstractmethod
    def extract_tracking_number(self, barcode: str) -> str:
        """Return the tracking number or raise ValueError for unsupported input."""
        raise NotImplementedError
