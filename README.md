# Hanabi
## The Game
Hanabi is a cooperative card game for 2-5 players with imperfect information. Players are unable to see their own cards but can see everyone else's cards. Each card has a color and a rank. To win, players must coordinate efficiently to reveal information to their teammates, such that the group can layout all cards in order. Players can give a hint to another player either by pointing out all of a player's cards of a chosen rank or color. However, each hint consumes a token, therefore in some scenarios players have to make decisions without perfect information. The game depends on implicit choices of all other players, which are observable to everyone


## Resources
https://www.sciencedirect.com/science/article/pii/S0004370219300116?via%3Dihub#se0090



## AI Context
I want to do a personal passion project to study reinforcement learning based on the board game Hanabi. I want this project to be one that I can show in my portfolio to quant trading roles, SWE internships and data science roles. I want it to go in depth and in breadth and have multiple layers of complexity. I have no experience in RL projects before, ideally want to use sci-kit learn but if there are other machine learning models more relevant or also maybe worthwhile to look at to implement, test throughout I am happy to dig deep into them. My end goal I hope to  create an application for 2 modes: single player against n bots or all bots against each other. These bots will use the model that has highest win rate/ stdev of performance, maybe I can train bots with different tendencies or modeled after different player archetypes? OR we can score the final outcome of the game based on efficiency? Somethine we can also look into later. I also hope that if playing against a player, the bot will learn to adapt to player tendencies. I want python to be my main language, I don't want to pay for an machine learning models, I want to document everything clearly, I want to use AI help. I want to use many machine libraries and be able to tie concepts from the fields I mentioned and skillsets into this big project. Comment on my current ideas so far, and suggest me a structure of files and folders and how to get started? Is python the best language for the game itself with the interface? I can use jupyter notebooks for testings.


## Applications in quant/DS field
- Acting on hidden info
- Bayesian updating
- Modelling behavior

## Archetypes
- Cautious
- Aggressive
- Clue-heavy
- Discard-heavy
(hand-build then train)

## Roadmap
- [v] Setup: venv or uv, pytest, ruff, CI
- [ ] Engine: Full rules, tests, play in terminal
- [ ] Baselines: Random bot + 3-4 rule bots; tournament runner; metrics
- [ ] Supervised learning: Clone rule bots with sklearn
- [ ] DQN, PPO self-play in PyTorch, starting on small variant
- [ ] Archetypes: Population of distinct agents; cross-play matrix (How each agent scores when paired w each other)
- [ ] Adaptation: Bayesian partner model + bandit policy selection
- [ ] App: Streamlit, play with n bots or watch bots play

## Tech Stack
|Tool|Role|
|---|---|
|scikit-learn|Copy decisions w supervised learning (behavioral cloning using logistic regression, random forest or gradient voosting); cluster player behavior (KMeans, GMM), archetype classifier, feature importance|
|PyTorch|Core RL, DQN then PPO w shared params for self-play
|Numpy|Speed up game engine so training faster|
|Gymnasium|Standard env interfaces to make env look professional|
|SHAP|Explain what models learned|
|TensorBoard|Experiment tracking|
|Pandas/Seaborn/Plotly|Analyze game logs|

## Game State
- Player order and turn
- Number of hints left
- All player hand cards
- Discarded cards (can be derived from remaining deck and cards in players' hands)
- Leftover deck
- Played cards: only most recent from each color
- Previous clues
- Lifes
- If no cards left to draw, each player play one more turn and then game ends. Remember who drew the last card
- Current score

## What verbs happen?
- If token available > Give hint re color or rank > Hint cannot touch zero cards > Hint cannot be for yourself
- Play card in hand > Correct then draw > incorrect then burn fuse > Draw card
- If some tokens removed > Discard a card > gain hint > Draw card
- Bot need to see whether hints available, whether they can place a card, whether they can discard, what hints known, any hints can lead to playing or discarding card
- If a color is complete, add a token

## How a game begins?
For real game:
- Reset token, fuse
- Deal hands, 5 if 2-3 players, 4 if 4-5 players 
- Pick starting player and order
For test:
- Reset token = 8, fuse = 3
- Deal smaller hand
- Test route: 2 colors, 2 players

## Harder questions
- Each player sees hands of the rest of the players, maybe add a known hands for each player?
- Illegal move? state decides if illegal, e.g. played wrong card > burn a fuse

## Game Design Considerations
- New card added to last slot, if card played/discarded, remove in place, shift other cards forward then add new card to last slow
- Deal cards one per round
- If all lives lost, score = 0 to punish reckless