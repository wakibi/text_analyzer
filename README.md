## Set up for the Text Analyzer project
_Note that the below assumes you are using a *nix platform and you have a basic understanding of git._
- To set up and run this project, install docker and docker-compose if you don't have them already installed. 
- Clone the repo and switch your working directory to the root of the repo
- Create a `.env` file and add your OpenAI key in the following format: `OPENAI_API_KEY=your_openai_api_key`
- Build the project by running `docker-compose build`
- Run the project by running `docker-compose run`
- The API end points are accessible via `http://localhost:8080/api/search/?keyword=localstack&topic=localstack&sentiment=positive` for search and `http://localhost:8080/api/analyze/` for analyzing. The analyze endpoint uses `POST` method and expects the payload in the format `{ "text": "Your text to analyze" }`

## Design choices

I set up the project in a way that different sub-folders contained specialized parts of the application. For example, the `api` sub-folder has the logic we use for returning data accessed via the API, the `integrations` sub-folder has logic that provides integrations to external systems and external API calls while the `core` sub-folder has the logic for the rest of the application. That way, it's easy to figure out which code sits where.

The class that's responsible for making calls to the LLMs (OpenAI APIs) has been implemented as a singleton to prevent race conditions and the data (corpora) used by `nltk` is being downloaded only when Django starts to enable us bootstrap `nltk` and improve latency and responsiveness when users start using the app. I opted to use `nltk` as opposed to forexample `spaCy` so due to it's diverse collection of corpora and openness to experimentation. I also used Django and Django rest-framework as the backbone for the database connections, ORM, and APIs. PostgreSQL has been used as the database backend for it's robustness, maturity and is production ready

## Trade-offs made because of time
- I was not able to add tests due to time constraints. Probably I would start with tests given extra time.
- I would have used `make` to take care of the project set up. Simply issue one command and it takes care of everything needed to bootstrap and get the project running - complete with tests where necessary
- I would also extend it to handle more languages - the stop words used were strictly English words
- I would also add the capability to use the users model of choice; for now we are only supporting OpenAI's `gpt-4o-mini` model
- Add cors headers
- I would possibly refactor and look at adding some of the variables under settings, together with using different settings for local, staging and production environments.
- Refactor and download the `nltk` corpora on the first run or when changes are detected instead of each time Django is started