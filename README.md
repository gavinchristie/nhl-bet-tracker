# The Degenerates App

Basically I had the idea, if you bet $1 per Habs game in a season always on the 
Habs winning would you end up ahead or lose money. Now, I don't actually want 
to spend ~$100 on this, so I figured it would be a good learning opportunity to 
learn about API and fetching and automating a python script.

## Initial Design

I want this to save the odds, scores, and win/lose to a CSV file. I'm thinking 
it will do the following:

1. Fetch the next scheduled game and schedule it to run a hour before. When it 
runs get the odds before the game starts and save them.
1. After the game (maybe always 4 hours after the start time?) fetch the score 
and game results.
1. With the odds and scores, calculate the return from the game

I also want the script to notify, I'm thinking either on discord or through Home 
Assistant, with the results every time it tries to fetch something. This gives 
the user a reliable way to see if the script is still running.