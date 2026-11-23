"""reflection_common.py -- write reflection.typ (questions) for Nos. 05-10.
The questions are the editor's, for a reading group or a class. No em dashes
(house style)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from to_typst import LECTURES, ROOT

Q = {
1: [
 'Kuyper says the battle is "principle against principle", and that apologetics alone "advanced us not one single step". What does he mean? Do you agree?',
 'He measures every life-system by its view of three relations: to God, to other people, and to the world. How would you describe your own answers to those three?',
 'Calvinism, he claims, put every person "before the face of God" directly, with no Church or priest standing in between. What follows from that for how we treat one another?',
 'Why does he insist that Calvinism is more than a church or a doctrine like predestination? What is gained, and what might be lost, by calling it a "life-system"?',
 '"In Calvinism my heart has found rest." What has given you that kind of rest, intellectually or spiritually?',
 'Some of his history (on race, nations, the Boers) belongs to 1898. How do you read an older author whose main argument you value but some of whose views you do not share?',
],
2: [
 'Kuyper says religion exists for the sake of God, not for our sake. How does that change the way we pray, worship or speak about faith?',
 'He argues that religion is "universal": it claims the whole person and the whole of life, not only feeling or Sunday. Where is it hardest for you to live that out?',
 'What does he mean by the sensus divinitatis, the sense of the divine that God himself plants in every person?',
 'He welcomes many denominations as a natural result of liberty of conscience. Is the variety of churches a loss, a gift, or both?',
 'The Calvinist, he says, lives "before the face of God" at work and at home, not only in church. What would that look like in your own work this week?',
 'Read his account of cards, theatre and dancing. What principle is he trying to protect, and how would you apply it to the entertainments of today?',
],
3: [
 'Kuyper grounds all authority in the sovereignty of God, and holds that government exists because of sin. What does that imply about the limits of the State?',
 'He rejects both the sovereignty of the people (Paris, 1789) and the sovereignty of the State (German philosophy). Why does he see both as dangerous?',
 '"Sphere sovereignty": the family, business, science and art each have their own God-given authority. Where do you see one sphere overrunning another today?',
 'He deplores the burning of Servetus and argues that Calvinism, rightly understood, leads to liberty of conscience. Is his argument convincing?',
 '"Conscience is never subject to man but always and ever to God Almighty." What does that ask of a government, and of a church?',
 'He wants a "free Church in a free State". How close is your own country to that ideal?',
],
4: [
 'Kuyper links belief in God\'s one ordered plan with the love of science. Does belief in an ordered world still motivate scientific work?',
 'What is "common grace", and why does it matter for a Christian who studies or teaches subjects other than theology?',
 'He says salvation is of great weight, but cannot be compared with "the much greater weight of the glory of our God". How does that change the value of ordinary study?',
 '"Liberty is for genuine science, what the air we breathe is for us." Who threatens the liberty of learning today?',
 'He says the real conflict is not between faith and science but between two kinds of science with two starting points. Where do you see that in your own field?',
 'He tells the story of the siege of Leiden and the founding of its university. What would a university founded "as a reward" for faithfulness look like now?',
],
5: [
 'Why, according to Kuyper, did Calvinism not create an architectural style of its own? Is his explanation persuasive?',
 'He calls art a gift of God to believers and unbelievers alike. How does that shape the way a Christian receives art made by unbelievers?',
 'He says the beautiful "has an objective existence", rooted in God, and is not only in the eye of the beholder. Do you agree?',
 'What did it mean for art to be "liberated" from the Church, and what did art gain and lose?',
 'He points to Dutch painting, which turned to ordinary people and ordinary life. What art helps you see the ordinary as God\'s world?',
 'He praises the Genevan psalm tunes and their composer, Bourgeois. What does the music of your own worship say about what you believe?',
],
6: [
 'Kuyper describes a culture losing its moral bearings in 1898. What parts of his diagnosis still sound current, and what parts do not?',
 'He says Christians should not copy the past "as if Calvinism were a petrefact", but go back to its living root. What would that mean for your community?',
 'He sees a possible alliance with Roman Catholics against unbelief, while holding to real differences. Where can Christians of different traditions stand together today?',
 'He lists four things Calvinists must do. Which seems most needed now?',
 'How does he use the doctrine of election to answer the question of differences between people and creatures? Is it a comfort, a difficulty, or both?',
 'The Aeolian harp: we cannot make the wind blow, but we can keep the harp ready. What would it mean for you to "keep the harp ready"?',
],
}

TEMPLATE = '''// reflection.typ -- questions for reflection. GENERATED by
// sources/kuyper-stone-lectures/reflection_common.py (edit there).

#pagebreak(weak: true)
#align(center, text(size: 7pt, tracking: 0.12em)[QUESTIONS FOR REFLECTION])
#v(0.1in)

#set enum(spacing: 0.9em, indent: 0pt, body-indent: 0.6em)

{items}
'''

for n, (folder, ordinal, title) in LECTURES.items():
    items = '\n\n'.join('+ ' + q.replace('#', '\\#') for q in Q[n])
    open(os.path.join(ROOT, 'titles', folder, 'reflection.typ'), 'w', encoding='utf-8').write(TEMPLATE.format(items=items))
print('ok')
