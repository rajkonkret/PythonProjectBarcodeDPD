from providers.dpd import DpdProvider

PROVIDERS = {
    DpdProvider.id: DpdProvider(),
}


def get_provider(provider_id: str):
    return PROVIDERS.get(provider_id)
