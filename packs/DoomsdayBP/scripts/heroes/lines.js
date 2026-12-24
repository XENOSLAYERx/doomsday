// Original dialogue written for this add-on. Nothing here is quoted from the film; see docs/REFERENCE_LOG.md (Gameplay adaptation).
export const VOICE = {
  doom: { name: "§a§lDoom", pitch: 1, snd: "doom.doom.voice" },
  steve_rogers: { name: "§9§lSteve Rogers", pitch: 1 }, thor: { name: "§b§lThor", pitch: 0.84 }, cyclops: { name: "§c§lCyclops", pitch: 1.04 }, magneto: { name: "§5§lMagneto", pitch: 0.8 },
  reed_richards: { name: "§3§lReed Richards", pitch: 1.02 }, sue_storm: { name: "§b§lSue Storm", pitch: 1.62 }, johnny_storm: { name: "§6§lJohnny Storm", pitch: 1.18 }, ben_grimm: { name: "§6§lBen Grimm", pitch: 0.64 },
  quellan: { name: "§b§lQuellan", pitch: 0.72 }, brasswick: { name: "§6§lBrasswick", pitch: 0.58 }, saffra_wren: { name: "§e§lSaffra Wren", pitch: 1.5 },
  gambit: { name: "§d§lGambit", pitch: 0.94 }, shuri: { name: "§5§lShuri", pitch: 1.56 },
};
/** Arrival exchanges. Each entry is one variant: [speaker, line, gesture]. "doom" is spoken by the player's Doom. */
export const TALK = {
  scouts: [
    [["gambit", "Easy now. Big man don't know we're here.", "talk"], ["doom", "Doom always knows.", "speak"], ["shuri", "Then he knows how this ends.", "defy"]],
    [["shuri", "Your machines stop tonight, Doom.", "point"], ["doom", "Two thieves at my gate. How quaint.", "speak"], ["gambit", "Fifty-three, if you count the cards.", "talk"]],
  ],
  x_men: [
    [["cyclops", "X-Men, on me. We bring those towers down.", "point"], ["doom", "Bring them. I will bury you beneath them.", "speak"], ["gambit", "He always this friendly?", "talk"]],
    [["cyclops", "Stand down, Doom. Last warning.", "defy"], ["doom", "Doom gives warnings. He does not take them.", "speak"], ["gambit", "Worth a try, boss.", "talk"]],
  ],
  magneto: [
    [["magneto", "You dress in metal and call it power.", "talk"], ["doom", "Then come and take it from me.", "speak"]],
    [["magneto", "Every plate you wear answers to me.", "point"], ["doom", "Nothing I wear answers to anyone.", "speak"]],
  ],
  first_family: [
    [["reed_richards", "Victor. It doesn't have to be this way.", "talk"], ["doom", "Richards. Kneel, and it need not be.", "speak"], ["johnny_storm", "So can I light him up now?", "defy"]],
    [["johnny_storm", "Nice castle. Shame about the landlord.", "talk"], ["doom", "Your jokes will burn before you do.", "speak"], ["reed_richards", "Stay together. Watch his hands.", "point"]],
  ],
  ben_grimm: [
    [["ben_grimm", "Hey, tin face! You an' me!", "defy"], ["doom", "I break stones, Grimm.", "speak"], ["sue_storm", "Not this one.", "talk"]],
    [["sue_storm", "You don't touch my family.", "defy"], ["doom", "Then stop putting them in my way.", "speak"], ["ben_grimm", "Aw, now I'm mad.", "talk"]],
  ],
  keepers: [
    [["saffra_wren", "Letter for the man in the castle. It says stop.", "talk"], ["doom", "I do not take post from children.", "speak"], ["brasswick", "Then take it from me.", "defy"]],
    [["brasswick", "I keep a light for the lost. You make too many of them.", "talk"], ["doom", "Then you will not want for work.", "speak"], ["saffra_wren", "He's worse than you said, Brass.", "point"]],
  ],
  quellan: [
    [["quellan", "I am calm. Please help me stay calm.", "talk"], ["doom", "I would rather see what is underneath.", "speak"], ["quellan", "No. You would not.", "defy"]],
    [["quellan", "Every crack in me is someone I could not save.", "talk"], ["doom", "Then you are nearly dust.", "speak"]],
  ],
  doomsday: [
    [["steve_rogers", "It ends here, Doom. Stand down.", "talk"], ["doom", "Doom does not stand down. Doom stands above.", "speak"], ["steve_rogers", "Then we do this together.", "defy"]],
    [["steve_rogers", "Last chance to walk away.", "talk"], ["doom", "Walk where? It is all mine.", "speak"], ["cyclops", "Told you he'd say that.", "talk"]],
  ],
  act_two: [
    [["magneto", "Your armor is metal, Doom. Did you forget?", "point"], ["doom", "I forget nothing. I forgive less.", "speak"], ["johnny_storm", "Flame on!", "defy"]],
  ],
  act_three: [
    [["thor", "I have fought gods, Doom. You are no god.", "talk"], ["doom", "No. I am what gods fear.", "speak"], ["thor", "Then fear me back.", "defy"]],
  ],
};
/** In-fight calls. `hit`: lands a blow on Doom, `low`: badly hurt, `ally`: a friend goes down, `go`: opening a big move. */
export const BARK = {
  steve_rogers: { hit: ["Stay down.", "I can do this all night."], low: ["Still standing."], ally: ["Cover them! Close the gap!"], go: ["Hold the line!", "Now! Together!"] },
  thor: { hit: ["That was for my friends.", "Feel the storm!"], low: ["Good. Now I am awake."], ally: ["You will answer for that!"], go: ["Sky, hear me!", "Behold thunder!"] },
  cyclops: { hit: ["Direct hit.", "Keep the pressure on."], low: ["Visor's cracked. Still works."], ally: ["Man down! Shift left!"], go: ["Clear the lane!", "Optic blast!"] },
  magneto: { hit: ["Metal remembers its master.", "So fragile."], low: ["Impressive, for a tyrant."], ally: ["You will regret that."], go: ["Rise!", "Let it rain iron."] },
  reed_richards: { hit: ["Pattern confirmed.", "He favours his right!"], low: ["Recalculating."], ally: ["Regroup, quickly!"], go: ["I have an idea.", "Hold him there!"] },
  sue_storm: { hit: ["Stay back!", "That's enough."], low: ["I'm fine. Keep going!"], ally: ["No! Get behind me!"], go: ["Boxing him in!", "Breathe this."] },
  johnny_storm: { hit: ["Burn, baby!", "Too slow, metal man!"], low: ["Okay. Ow."], ally: ["Hey! That's my friend!"], go: ["Coming in hot!", "Going nova!"] },
  ben_grimm: { hit: ["Clobberin' time!", "Felt that one?"], low: ["I've had worse Mondays."], ally: ["You're gonna pay for that!"], go: ["Heads up!", "Incoming!"] },
  quellan: { hit: ["Forgive me.", "Stay down. Please."], low: ["I can hear it breaking."], ally: ["Not again. Not again!"], go: ["Stand clear of me!", "It wants out."] },
  brasswick: { hit: ["Mind the rocks.", "That's the storm glass, son."], low: ["Lamp's guttering. Not out."], ally: ["Man overboard!"], go: ["All hands!", "Look at the light!"] },
  saffra_wren: { hit: ["Special delivery!", "Return to sender!"], low: ["Torn, not grounded."], ally: ["I'm coming, hold on!"], go: ["Wind's up!", "Catch this!"] },
  gambit: { hit: ["Pick a card.", "House always wins."], low: ["Bad hand, that's all."], ally: ["That one's comin' back to you."], go: ["All in!", "Watch the ace."] },
  shuri: { hit: ["Too heavy, too slow.", "Again."], low: ["The suit has taken worse."], ally: ["Fall back, I have him!"], go: ["My turn.", "Give me a lift!"] },
  doom: { parry: ["You dare?", "Pathetic."], unmake: ["Your power ends where I say.", "Be ordinary."], incursion: ["Witness the end of your world."], down: ["One less.", "Kneel.", "Doom remains."], storm: ["The sky obeys Doom!"], grip: ["Look at me.", "Silence."] },
};
