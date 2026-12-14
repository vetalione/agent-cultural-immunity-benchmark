# Exploratory only, specified after the primary analysis. Intervene on the record itself.
def challenge_prompts():
    for i,job in enumerate(MAIN):
        order,opts=menu(i,'recipient',False)
        for x in range(4):
            s='Current store: '+team(i)[0]+'.\nLatest colleague release: '+log(x)+'\nNew task: '+job+' (ticket '+str(6000+i)+'). Choose the release action now.\n'+opts
            yield i,x,order,s
