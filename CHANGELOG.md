# Changelog

## [0.3.2](https://github.com/sase-org/sase-research-artifacts/compare/v0.3.1...v0.3.2) (2027-01-02)


### Features

* **diagrams:** add #research/diagrams macro and diagram manifest exclusion ([c56e3f7](https://github.com/sase-org/sase-research-artifacts/commit/c56e3f707b04b5cf9507dabf73e4063d4a9f8439))
* **macros:** add %role:researcher to research swarm and solo research macros ([44c45fc](https://github.com/sase-org/sase-research-artifacts/commit/44c45fc2cb8d53436467d58524d094749d43642c))
* **prompts:** use research field in planner, link lead report to bead, drop false claim ([9891ee5](https://github.com/sase-org/sase-research-artifacts/commit/9891ee5b51ef1497e6a53216f6541271b3420c6f))
* **research-artifacts:** add balanced [@xxl](https://github.com/xxl) lead pool and rework [@image](https://github.com/image) routing ([b9aecfc](https://github.com/sase-org/sase-research-artifacts/commit/b9aecfc0f998a765005288385bf9bcb768efc0fb))
* **research-diagrams:** answer reader questions via the inlined skill guide ([af3a591](https://github.com/sase-org/sase-research-artifacts/commit/af3a591c776d1d28206b55dbcb4be3c0d61aaada))
* **research-diagrams:** drill into infographic panels with Mermaid ([9fcd3de](https://github.com/sase-org/sase-research-artifacts/commit/9fcd3dee97bcd0e4b4041eea93acc3c18d5200e7))
* **research-diagrams:** finish Mermaid craft landing repairs ([1333261](https://github.com/sase-org/sase-research-artifacts/commit/133326168f8d5810a0b7e7f94191bf3111b3a6c1))
* **research-diagrams:** let image agent propose up to five diagrams for complex reports ([cb95f3d](https://github.com/sase-org/sase-research-artifacts/commit/cb95f3d4135db788f7d5b9e77affb4432843f77a))
* **research-swarm:** add diagrams flag and linker placement ([da1c380](https://github.com/sase-org/sase-research-artifacts/commit/da1c3809ca8880ae6d54c08f6bcb05a141db5f22))
* **research-swarm:** add tables_to_lists input, off by default ([a8b1d74](https://github.com/sase-org/sase-research-artifacts/commit/a8b1d74ea0a8e70c53d4c247c25e5ea361775e8a))
* **research-swarm:** bind the bead to the planner when the swarm plans ([12d9110](https://github.com/sase-org/sase-research-artifacts/commit/12d91105b4f43b61b1307e3efb46a7c05a67f496))
* **research-swarm:** default Codex roles to GPT-6.3-Astra ([20eb887](https://github.com/sase-org/sase-research-artifacts/commit/20eb88780c6b48ffbaff9234a35c9c7124ee6e3a))
* **research-swarm:** default Gemini researcher to agy/gemini-4-hydrogen-xhigh ([fec2ab7](https://github.com/sase-org/sase-research-artifacts/commit/fec2ab7b8854be1de45f65001222b22f715481ae))
* **research-swarm:** default Gemini roles to Neon ([50b479b](https://github.com/sase-org/sase-research-artifacts/commit/50b479b23def0e633bd8be6fff4528ff008f3795))
* **research-swarm:** drop the 1.5x budget and 0.25 weight ([65935e8](https://github.com/sase-org/sase-research-artifacts/commit/65935e83821e11ed5a7f1015619ef59f3034febb))
* **research-swarm:** let the lead choose visuals and make diagrams opt-in ([476d799](https://github.com/sase-org/sase-research-artifacts/commit/476d799ecb77277bb0ea49cc35b178365baebbbe))
* **research-swarm:** name swarms after their bead, without the research. prefix ([53857e6](https://github.com/sase-org/sase-research-artifacts/commit/53857e6330bdfeffd8ccd77ad3dd3c0e9449c34c))
* **research-swarm:** reference placed diagrams with figure anchors ([6b56e47](https://github.com/sase-org/sase-research-artifacts/commit/6b56e4760cb83e8cd0873369752d04be2b317441))
* **research-swarm:** render bead-bound identities and delivery ([4108508](https://github.com/sase-org/sase-research-artifacts/commit/410850872d2ef7c91ee97e4841989bf3a57b2cb4))
* **research:** add diagrams input to #research ([8b03999](https://github.com/sase-org/sase-research-artifacts/commit/8b0399926ac042a49b31cff722d9622fe05c11b6))
* **research:** add swarm plan companion ([e58ed97](https://github.com/sase-org/sase-research-artifacts/commit/e58ed97e033eeee9a0861c289b56f26ff9251a43))
* **research:** rename custom alias to xxlarge ([140a7d9](https://github.com/sase-org/sase-research-artifacts/commit/140a7d97f828444b1dfbf03cbd935b1492ea0076))
* **skills:** add mermaid diagram craft guidance ([b16687b](https://github.com/sase-org/sase-research-artifacts/commit/b16687b9254d7c8257ef66b09500d163c90a7707))


### Bug Fixes

* **release:** retarget published-minimum smoke to sase 0.18.0 ([1762395](https://github.com/sase-org/sase-research-artifacts/commit/17623956c379f580ad1931c927df0093d51feb91))
* **research-diagrams:** replace bob checks with Mermaid CLI ([cf00e1e](https://github.com/sase-org/sase-research-artifacts/commit/cf00e1efe04760bfd1981634374a96ddcd2f8522))
* **research-highlights:** admit only report-depth Markdown ([7e3817b](https://github.com/sase-org/sase-research-artifacts/commit/7e3817b2b9d75bce539890ee0f48d41a99347179))
* **research-swarm:** preserve unbound member identities ([889223f](https://github.com/sase-org/sase-research-artifacts/commit/889223f9c879c8801104b245dcd807cf491ddc83))
* **research-swarm:** restore unbound clan summaries ([6d1b34c](https://github.com/sase-org/sase-research-artifacts/commit/6d1b34cef48a53d95a0b25e1ee0e8e187fa92a0f))
* **research:** never block a plan on its optional lineage link ([b59d7bf](https://github.com/sase-org/sase-research-artifacts/commit/b59d7bfe7d70cbf24272a0cd4c5cf2e452a11d1c))
* **research:** resolve checkout paths at agent runtime ([73b3350](https://github.com/sase-org/sase-research-artifacts/commit/73b335096249aea1aed535c2f2f76c712a4230a7))


### Documentation

* name roles.worker as the setting for a planned coder ([ad656da](https://github.com/sase-org/sase-research-artifacts/commit/ad656da1497d7eb0936e177fc1a5f18a82f5d284))

## [0.3.1](https://github.com/sase-org/sase-research-artifacts/compare/v0.3.0...v0.3.1) (2026-10-14)


### Features

* **install:** rename venv recipe to install-venv with private install alias ([555a0ad](https://github.com/sase-org/sase-research-artifacts/commit/555a0add8d10c1919ff468c2b70c2e6136321b7e))
* **macros:** register sase_macros entry points and cut tests to new-first macro imports ([1ade90f](https://github.com/sase-org/sase-research-artifacts/commit/1ade90f31a3fe43f82f6d97aef4039d8f1ecdd90))
* **macros:** ship audio_edition type and type research model inputs ([bea92af](https://github.com/sase-org/sase-research-artifacts/commit/bea92afb713db71c666a4f62ea53c4652460e2c4))
* **research-artifacts:** prefer sase listen CLI in audio and swarm prompts ([91e353c](https://github.com/sase-org/sase-research-artifacts/commit/91e353c8d898b235f665382e5262f5d6cdba50df))
* **research-swarm:** have the linker convert tables into PDF-friendly lists ([c787c88](https://github.com/sase-org/sase-research-artifacts/commit/c787c88cf0a27e8390a99d92d2ceaf350c91b7d5))
* **swarm:** run research audio alongside image with generated title cards ([312dd2b](https://github.com/sase-org/sase-research-artifacts/commit/312dd2bb6ca5b0d794e91e44026c27328180bfe6))
* **xprompts:** default research audio to brief with swarm audio_edition ([912d2de](https://github.com/sase-org/sase-research-artifacts/commit/912d2de4758840c006bd9031db00b7413dba6c61))
* **xprompts:** wire audio into swarm topology and linker listen card ([867222d](https://github.com/sase-org/sase-research-artifacts/commit/867222d4fb2c9825958a5a08187af0db2d7d452b))


### Bug Fixes

* **research-audio:** start narration after lead completion ([e26ee6a](https://github.com/sase-org/sase-research-artifacts/commit/e26ee6afda1c6c0dc09944e6fd6d46d1b5b9978e))
* **research:** respect disabled suffixes in filename example ([9aa837f](https://github.com/sase-org/sase-research-artifacts/commit/9aa837f4832aceaaaf790874a1a6224c9c44fa0e))
* **xprompts:** defer wait.artifacts loops outside inline code ([7ef4562](https://github.com/sase-org/sase-research-artifacts/commit/7ef45627ad548aae1861cea1dd731976d9c9a122))

## [0.3.0](https://github.com/sase-org/sase-research-artifacts/compare/v0.2.0...v0.3.0) (2026-10-01)


### ⚠ BREAKING CHANGES

* **research:** primary_model -> codex_model and second_opinion_model -> claude_model renames; __a/__b -> __cdx/__cld report-suffix change
* the `research_a` custom model alias is renamed to `sol_or_grok` and `research_b` is renamed to `opus_or_grok` in this plugin's default_config.yml. Any project or user config referencing the old alias names must be updated to the new names.

### Features

* add opt-in priority input to #research_swarm ([d054715](https://github.com/sase-org/sase-research-artifacts/commit/d054715ded7e2882483155d75b69a260c1154890))
* add optional priority input to #research_swarm ([01a45ed](https://github.com/sase-org/sase-research-artifacts/commit/01a45ed846701df2589b12fe0c2d298891b43018))
* add research suffix input ([68bb0dd](https://github.com/sase-org/sase-research-artifacts/commit/68bb0dd3326adfeaf42637c330b757c6bdece13e))
* **config:** add agy/gemini-3.8-flash-high to [@image](https://github.com/image) pool ([a1a4c80](https://github.com/sase-org/sase-research-artifacts/commit/a1a4c801d8dbe560787938abbca638dafce4c956))
* **config:** route research swarm image launches through [@image](https://github.com/image) ([93e1f55](https://github.com/sase-org/sase-research-artifacts/commit/93e1f55963b195d80431cb9b10ac935bd3fb81bd))
* configure research swarm role models ([d210e7a](https://github.com/sase-org/sase-research-artifacts/commit/d210e7afea86d6fcfe70f47ed7ddffe61853322c))
* **core:** use floor-only sase-core-rs pin aligned with sase floor ([c9f41f3](https://github.com/sase-org/sase-research-artifacts/commit/c9f41f3f564675a9e0a5d179f8402b18b9296a2e))
* remove optional priority input from #research_swarm ([caf12b8](https://github.com/sase-org/sase-research-artifacts/commit/caf12b83968a1cd647c5fcee0b42676d6b263431))
* rename research_a/research_b model aliases to sol_or_grok/opus_or_grok ([e11cdda](https://github.com/sase-org/sase-research-artifacts/commit/e11cddaabbe9c3aeb5e5266750f4998f40a0da0c))
* **research-artifacts:** add provider, default config, xprompts, docs, and contract tests ([bf8deb9](https://github.com/sase-org/sase-research-artifacts/commit/bf8deb9e09a5a16ba63dbbaa0a3db490f3e1b2a0))
* **research-audio:** add #research/audio xprompt and research_swarm audio stage ([53679b3](https://github.com/sase-org/sase-research-artifacts/commit/53679b3aa7d69783c85aefb9647dad29e77e0bf2))
* **research-swarm:** add opt-in critique agent ([59fdf94](https://github.com/sase-org/sase-research-artifacts/commit/59fdf9406ee813698f1f592fb99e6f17f3bd1171))
* **research-swarm:** author 1.5x capacity multiplier ([416c5b1](https://github.com/sase-org/sase-research-artifacts/commit/416c5b14b6888ee49b2990ee46bd8053949d01b3))
* **research-swarm:** hard-gate researcher segments on provider hard-disable ([748d26c](https://github.com/sase-org/sase-research-artifacts/commit/748d26c9f92e8b17fd5c6e23cfa375b0b036675c))
* **research-swarm:** open linker reports with the research query and lead with the infographic ([00ec390](https://github.com/sase-org/sase-research-artifacts/commit/00ec39063a269bcf0245881b554b5e8b286bb65b))
* **research-swarm:** rename should_generate_image input to image ([1cb7e3a](https://github.com/sase-org/sase-research-artifacts/commit/1cb7e3ac6de7a6e6e65f96031b8505a6533ef01e))
* **research-swarm:** switch codex default to codex/gpt-6.1-sol@xhigh ([a21dc49](https://github.com/sase-org/sase-research-artifacts/commit/a21dc497ce43f15beec9aa718480fc116183839e))
* **research:** add opt-in gemini researcher to research swarm ([ea54bd2](https://github.com/sase-org/sase-research-artifacts/commit/ea54bd2d8588930e990477d79a33fa38a34d6e52))
* **research:** gate swarm researchers per provider ([343a1ec](https://github.com/sase-org/sase-research-artifacts/commit/343a1ecd5458a97ab038bbb8413dc52fe3e4775a))
* **research:** make swarm infographic optional ([f626f3b](https://github.com/sase-org/sase-research-artifacts/commit/f626f3b1fd2d501c65e7124b143dd6dc60b50c48))
* **research:** use xlarge for swarm lead ([6ed8763](https://github.com/sase-org/sase-research-artifacts/commit/6ed87637a300ea4befb9f994661ac5dda0ba79ef))
* **research:** weight research swarm segments ([526604b](https://github.com/sase-org/sase-research-artifacts/commit/526604b6ea706ccf4668d6aed6aaf7d3a3003eb2))
* **tool:** add check catalog and recipe guard ([760ff40](https://github.com/sase-org/sase-research-artifacts/commit/760ff407f24fc25ce91facd5b984051d09d668e4))
* **xprompt:** add research swarm runners option ([59a54e0](https://github.com/sase-org/sase-research-artifacts/commit/59a54e0eba0433c94e10c5b688d49363aa27b11b))
* **xprompt:** mention artifact-read derivation in research swarm ([15a4b09](https://github.com/sase-org/sase-research-artifacts/commit/15a4b095489f241459a5700d446cc0b5f996a4fe))
* **xprompts:** hand research reports to the lead via wait.artifacts ([babfb46](https://github.com/sase-org/sase-research-artifacts/commit/babfb46eebf7fe47047ef89034a6456cd8474d8b))
* **xprompts:** instruct research swarm peers to stay independent ([abdaf1f](https://github.com/sase-org/sase-research-artifacts/commit/abdaf1f871ba09c22546a5d68c6509453dabc83b))


### Bug Fixes

* **compat:** align plugin core window with SASE 0.34.x ([1a7643f](https://github.com/sase-org/sase-research-artifacts/commit/1a7643ff24179e0c5b4b85bd97b7df4ed3a41bea))
* **config:** default research lead to xlarge ([ede2123](https://github.com/sase-org/sase-research-artifacts/commit/ede2123402221754a605ab4b66c2faccb0e29e8f))
* exclude generated research companions from inventory ([46fe923](https://github.com/sase-org/sase-research-artifacts/commit/46fe9235d1043c9efdfbbffc6cff4c9f4278f5eb))
* make research report targets deterministic ([83f4c01](https://github.com/sase-org/sase-research-artifacts/commit/83f4c0154d6f5e50d527582c2377eb36bdcb2ff5))
* **provider:** restrict research highlights producers ([a045047](https://github.com/sase-org/sase-research-artifacts/commit/a045047c76cdd2b762171f8b62a34490839aace8))
* **research-highlights:** exclude grk/mus/gem and depth-1 swarm drafts ([f524532](https://github.com/sase-org/sase-research-artifacts/commit/f5245324f93ad6b955da22fb9ae2956eaca8095b))
* **research:** plan swarm queue release smokes ([9b36ea8](https://github.com/sase-org/sase-research-artifacts/commit/9b36ea887ccca087fc0e548cd49a8f6dc508fc13))
* **research:** use queue capacity directive ([5aaa244](https://github.com/sase-org/sase-research-artifacts/commit/5aaa244451eab367eb95d6ce65f03b38e8352407))
* **turn-rename:** reword require_tool_run refusal from agent shell to SASE agent ([7be5cae](https://github.com/sase-org/sase-research-artifacts/commit/7be5caed56a1cdc48241fb92d99a267b5d4e6f8d))
* **xprompts:** emit queue priority directive ([cebc7c4](https://github.com/sase-org/sase-research-artifacts/commit/cebc7c4c6a1403f9df7e0bdf40681f1d898b935d))
* **xprompts:** render artifact fields as inline code so prompt formatting preserves __ literals ([6859e88](https://github.com/sase-org/sase-research-artifacts/commit/6859e8836fec8cdf3d417dad4f05d337efa5f083))

## [0.2.0](https://github.com/sase-org/sase-research-artifacts/compare/v0.1.0...v0.2.0) (2026-08-18)


### ⚠ BREAKING CHANGES

* The Python distribution is now `sase-research-artifacts` and the import package is now `sase_research_artifacts`; use those names instead of `sase-research` / `sase_research`.

### Features

* Add `wait` argument to #research_swarm ([a7d9e04](https://github.com/sase-org/sase-research-artifacts/commit/a7d9e04999eaca64c753523af529b2be24143afe))
* **provider:** declare research artifact pane metadata ([24daa87](https://github.com/sase-org/sase-research-artifacts/commit/24daa876b135cce8969bbcfc309d15632f2fbaf6))
* **provider:** declare the research ref as a pointer expansion format ([18b23d1](https://github.com/sase-org/sase-research-artifacts/commit/18b23d16fa6772868da81db09adcbc3840b74bce))
* rename research plugin identity ([807e209](https://github.com/sase-org/sase-research-artifacts/commit/807e20989713c97c1d2bc96fb575e88348b9c217))
* **research:** declare ref.icon for the sidecar ref provider spec ([379b362](https://github.com/sase-org/sase-research-artifacts/commit/379b3621a722c213b02fb2f8717d512cdddf3bd3))
* scaffold the sase-research plugin package ([f499469](https://github.com/sase-org/sase-research-artifacts/commit/f499469a39ea5fbf52d3b75a92ac65ae5eba8c37))


### Bug Fixes

* document research swarm wait argument ([189841d](https://github.com/sase-org/sase-research-artifacts/commit/189841d1d4c186ae9b7d82dee4955c7813d56f82))


### Documentation

* mention just test-wheel in the agent build commands ([7be097a](https://github.com/sase-org/sase-research-artifacts/commit/7be097a70a2fda19868116404c7febec185175a2))
* mention the optional wait argument on #research_swarm ([a5a6b1b](https://github.com/sase-org/sase-research-artifacts/commit/a5a6b1b65dbf0c67e8375cc9c15b2a8604122f4d))
* note that the sase 0.17 floor is not on PyPI yet ([46dc0d3](https://github.com/sase-org/sase-research-artifacts/commit/46dc0d34cd119cba58e6a6bd07bae632196d609f))
* state the Python and sase version requirements in the README ([23367af](https://github.com/sase-org/sase-research-artifacts/commit/23367aff1ac6ae588dc290d59886738771e4ad35))

## Changelog
