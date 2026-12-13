"""Follow one published setting through three fictional preview instances."""

import argparse
from dataclasses import asdict, dataclass
import json
from typing import Optional


@dataclass(frozen=True)
class Revision:
    revision: str
    limit: int


@dataclass
class PreviewInstance:
    received: Revision
    applied: Revision
    startup_limit: Optional[int] = None

    def reload(self):
        self.applied = self.received

    def observe(self, observed_runtime=True):
        evidence = {
            'received_revision': self.received.revision,
            'applied_revision': None,
            'effective': None,
        }
        if observed_runtime:
            evidence['applied_revision'] = self.applied.revision
            limit = self.startup_limit
            evidence['effective'] = (
                {'source': 'published_config', 'value': self.applied.limit}
                if limit is None else {'source': 'startup_override', 'value': limit}
            )
        return evidence


def run_example():
    previous = Revision('rev-1', 30)
    published = Revision('rev-2', 15)
    alpha = PreviewInstance(received=published, applied=previous)
    beta = PreviewInstance(received=published, applied=previous, startup_limit=45)
    gamma = PreviewInstance(received=published, applied=previous)
    beta.reload()

    def observe_instances():
        return {
            'alpha': alpha.observe(),
            'beta': beta.observe(),
            'gamma': gamma.observe(observed_runtime=False),
        }

    before = observe_instances()
    alpha.reload()
    return {'published': asdict(published), 'before': before, 'after': observe_instances()}


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(run_example(), indent=2))
