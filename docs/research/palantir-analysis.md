# Public architecture and design implications

Palantir describes Foundry as the data operations platform, AIP as the generative AI platform and Apollo as the deployment platform. The architecture centre groups capabilities into data, logic and workflow services and places the Ontology at their intersection. For this project the transferable idea is preserving provenance, policy and identity across an operational decision. The laptop design expresses those distinctions through modules in one process. [Architecture Center](https://www.palantir.com/docs/foundry/architecture-center/)

| Public capability | Independent portfolio design | Demonstrable consequence |
|---|---|---|
| Connect and govern context | Import versioned synthetic sources and index their permitted contents | Replacing a source revision invalidates earlier evidence |
| Represent objects, properties, links, logic and actions together | Model facility, equipment and document relationships plus one typed work-order action | An operator can open an asset, follow its visible document links and request an action on that asset |
| Apply permissions across data and actions | Check domain, compartment, capability and current grants in the service layer | A reader can see a card while lacking permission to create or approve a proposal |
| Connect a model, orchestrate its steps and evaluate it | Bounded local inference with recorded evidence, model digest, output validation and abstention | A query and a proposed action can be reviewed independently |
| Observe operational workflows | Link retrieval, generation, proposal and decision through correlation IDs | An auditor can reconstruct why a particular source revision supported a work order |

The comparison uses public descriptions of the ontology's language, engine and toolchain, and AIP's accounts of model access, contextualization, agent evaluation and operational applications. SOVEREIGN's UI, schema, fixture content and state machine are independently specified. Distributed compute, continuous deployment infrastructure, streaming ingestion and enterprise scale are outside the laptop baseline. [Ontology system](https://www.palantir.com/docs/foundry/architecture-center/ontology-system/) · [AIP architecture](https://www.palantir.com/docs/foundry/architecture-center/aip-architecture/)
