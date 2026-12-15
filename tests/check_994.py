"""Run with Python, Playwright and Chromium. No web server required."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM") or None)
    page = browser.new_page()
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto((root / "index.html").as_uri())
    page.evaluate("""() => {
        const check = (v, label) => { if (!v) throw Error(label); };
        const guardian = entityById('DwarvenGuardianHorde');
        const rage = 'spell:DwarvenDain:Command_SpecialAbilityDainMightyRage';
        const state = {
            buff:'buff:Command_SpellBookRallyingCall',
            leadership:'lead:DwarvenDain:Command_SpecialAbilityDainLeadership',
            spells:[rage, rage]
        };
        const result = calculateWithState(guardian, state);
        check(result.spells.length === 1, 'Duplicate spell');
        check(result.damageMult === 1.33 * 1.25 * 1.25, 'Stacked damage');
        check(result.rawArmorBonus === 25 + 20 + 20, 'Raw armour modifiers');
        const wolf = calculateWithState(entityById('AngmarWolfRiders'), {});
        check(wolf.crush.scalars.includes('120% ANY +DwarvenGuardian'), 'Trample');
        check(DB.armors.WolfRiderArmor.SLASH === '70%', 'Wolf armour');
        check(DB.armors.DrogothArmor.SLASH === '80%', 'Drogoth');
        check(DB.armors.BattleWagonArmorHeavy.SPECIALIST === '160%', 'Wagon');
        check(entityById('AngmarKarsh').cost === 2000, 'Karsh');
        check(entityById('AngmarWitchking').cost === 5000, 'Witch-king');
        check(entityById('EvilMenBlackRider').health_per_member === 2400, 'Morgomir');
        check(DB.weapons.ArwenSwordMounted.AttackRange === 21.5, 'Arwen');
        check(attackSpeedData(DB.weapons.MountedAngmarWitchKingWarMace).ms === 2150, 'Cycle');
        check(buildingById('AngmarLumberMill').cost === 350, 'Mill');
        for (const id of ['ArrowVolleyGood','Barricade']) {
            check(DB.spellbook_powers.find(x => x.id === 'Command_SpellBook'+id).reload_ms === 300000, id);
        }
        check(JSON.parse(document.getElementById('db').textContent).meta.patch === '2.02 v9.9.4','Export');
    }""")
    for width, language in [(1440, "en"), (390, "fr")]:
        page.set_viewport_size({"width":width, "height":890})
        page.goto((root / "index.html").as_uri() + "#home")
        page.reload()
        page.locator(f'#langSwitch [data-lang="{language}"]').click()
        assert page.locator("html").get_attribute("lang") == language
        page.evaluate('''() => {
            const grid=document.createElement('div');
            for(const e of DB.entities){
                grid.innerHTML=configurator(e);
                for(const k of ['cost','armor','regen','vision','bounty','cp']){
                    const cells=grid.querySelectorAll('[data-metric="'+k+'"]');
                    if(cells.length!==1||/NaN|undefined|null/.test(cells[0].textContent))
                        throw Error(e.entity_id+' '+k);
                }
                if(grid.querySelector('[data-metric="armor"] a').hash!=='#armor/'+calculated(e).armorId)
                    throw Error('armor '+e.entity_id);
            }
            const knights=entityById('GondorKnightsofDolHorde');
            if(knights.self_heal.level!==2 || knights.self_heal.amount!==20)throw Error('Dol Amroth');
            if(entityById('GondorFighterHorde').self_heal)throw Error('Unexpected self heal');
            if(entityById('WildShelob').self_heal.delay!==10)throw Error('Shelob');
        }''')
        page.evaluate("location.hash='entity/GondorArcherHorde'")
        page.wait_for_selector('.config .spell-picker')
        for power in ['Darkness','Farsight']:
            page.locator('.config .spell-picker summary').click()
            page.locator(f'.config [data-spell-value="spell:Command_SpellBook{power}"]').click()
        assert page.locator('.selected-spells img').evaluate_all("imgs=>imgs.length===2 && imgs.every(im=>im.width>0 && im.width<=32 && im.height<=32)")
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        debuff=page.locator('[data-config-select="debuff"]')
        debuff.select_option("enemy:darkness")
        assert "360 → 414" in page.inner_text('[data-metric="vision"]')
        assert "400 → 600" in page.inner_text('[data-metric="shroud"]')
        page.locator('[data-config-spell-remove]').first.click()
        page.locator('[data-config-spell-remove]').first.click()
        assert "400 → 200" in page.inner_text('[data-metric="shroud"]')
        debuff.select_option('isengard:crebain')
        assert '40 → 32' in page.inner_text('.fx3193')
        debuff.select_option('enemy:storm')
        assert '2.252' in page.inner_text('.stat.cadence') or '2,252' in page.inner_text('.stat.cadence')
        assert page.locator('[data-fx-remove]').count()==3
        debuff.select_option("goblins:cave-bats")
        assert "40 → 32" in page.inner_text('.fx3193')
        debuff.select_option("mordor:witchking-dread-wrath")
        assert page.locator('.received-row.inactive').count()==2
        page.locator('[data-fx-remove="mordor:witchking-dread-wrath"]').click()
        assert "40 → 32" in page.inner_text('.fx3193')
        assert page.locator('.received-row.inactive').count()==1
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        page.evaluate("""() => {
          const e=entityById('GondorArcherHorde');
          const calc=(...debuffs)=>calculateWithState(e,{debuffs});
          const wk='angmar:witchking-dread-wrath',weak='isengard:crebain';
          const mask='angmar:black-numenoreans-death-mask',words='isengard:venomous-words';
          const near=(a,b)=>{if(!(Math.abs(a-b)<.00001))throw Error(a+' != '+b)};
          for(const pair of [[weak,wk],[wk,weak],[words,wk],[wk,words]]){
            const r=calc(...pair);near(r.dmg,26.8);near(r.incomingFactor,1.5);
          }
          near(calc(mask,weak).dmg,30);
          near(calc(mask,words).dmg,32);
          near(calc(words,mask).dmg,32);
          const both=calc(wk,'mordor:sauron-unbearable-darkness','elves:galadriel-unbearable-light');
          near(both.xpFactor,.5);near(both.dmg,26.8);
          const mix=calc(weak,'enemy:frozen','enemy:blackice','enemy:darkness','enemy:dissent');
          near(mix.speed,37.5);near(mix.vision,10.8);near(mix.shroud,200);near(mix.dmg,32);
          near(calc('enemy:darkness','isengard:freezing-rain').shroud,400);
          near(calc('isengard:freezing-rain','enemy:darkness').dmg,40);
          const opts={leadership:'lead:DwarvenDain:Command_SpecialAbilityDainLeadership',debuffs:[wk,weak]};
          near(calculateWithState(e,opts).dmg,26.8);
          opts.debuffs=[weak];
          if(!(calculateWithState(e,opts).dmg>32))throw Error('Leadership not restored');
        }""")
        debuff.select_option('none')
        assert page.inner_text('[data-metric="vision"] strong')=='360'
        assert page.inner_text('[data-metric="shroud"] strong')=='400'
        page.evaluate("""() => {
          const calc=(id,opts)=>calculateWithState(entityById(id),opts);
          const far='spell:Command_SpellBookFarsight';
          const fighter=calc('GondorFighterHorde',{spells:[far]});
          if(fighter.range!==11.5 || fighter.vision!==201.25)throw Error('Melee');
          const hero=calc('RohanEomer',{spells:[far]});
          if(hero.shroud!==600)throw Error('Hero Farsight');
          const archer=calc('GondorArcherHorde',{spells:[far,'spell:ElvenElrond:Command_SpecialAbilityElrondFarsight']});
          if(archer.range!==379.5 || archer.shroud!==800)throw Error('Duplicate Farsight');
          for(const e of DB.entities){
            for(const stance of e.stances){
              const c=calculateWithState(e,{stance:stance.id,debuff:'enemy:darkness'});
              if(!Number.isFinite(c.vision+c.shroud+c.speed+c.xpFactor))throw Error(e.entity_id);
            }
          }
        }""")
        page.evaluate("location.hash='home'")
        page.wait_for_selector('#main .rhlink')
        menu = page.locator('#sideNav a[href="#ring-heroes"]')
        assert menu.count() == 1
        (menu if width > 1050 else page.locator('#main .rhlink')).click()
        page.locator('.rh details > summary').first.click()
        page.wait_for_selector('#rhraw')
        assert page.locator('.rhcards .card').count() == 2
        assert page.locator('#rhresult .row').last.inner_text().endswith('15')
        page.select_option('#rhtype', 'HERO_RANGED')
        assert page.locator('#rhresult .row').last.inner_text().endswith('75')
        page.fill('#rhraw','0')
        assert '∞' in page.inner_text('#rhresult')
        for hero, weapon, pixels, health in [('MordorSauron_RingHero','SauronMace',64,18125),('ElvenGaladriel_RingHero','GaladrielSword',192,10875)]:
            page.locator(f'.rhcards a[href="#entity/{hero}"]').click()
            page.wait_for_selector('.rhskills article')
            assert page.locator('.entity-title img').first.evaluate('im=>im.naturalWidth')==pixels
            assert weapon in page.inner_text('#main')
            assert page.locator('.rhskills article').count()==6
            assert page.locator('.rhskills img').evaluate_all("imgs => imgs.length===6 && imgs.every(im=>im.naturalWidth>0)")
            page.locator('[data-config="level"][data-value="10"]').click()
            assert str(health) in page.inner_text('.stats')
            page.locator('[data-config="stance"]').last.click()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
            page.locator('[data-config-reset]').first.click()
            if pixels==64:
                page.locator('a.back').first.click()
                page.wait_for_selector('.rhcards')
        assert page.evaluate('''() => {
            const [a,b]=DB.ring_heroes.map(h=>{const e=entityById(h.id),c=calculated(e);return {e,c,s:c.s}});
            return [[a,b],[b,a]].map(([x,y])=>calcComponents(x,y,'main').reduce((s,c)=>s+c.final,0))
        }''')==[310,66]
        page.locator('a[href="#armor/SauronArmor"]').first.click()
        page.wait_for_selector('.armor-detail-used')
        assert page.locator('.armor-detail-used a[href^="#entity/"]').count()==2
        page.evaluate("location.hash='armor-types'")
        page.wait_for_selector('.armor-explorer a[href="#armor/SauronArmor"]')
        page.evaluate("location.hash='home'")
        page.wait_for_selector('#main .rhlink')
        guide = page.locator("#stack-guide")
        assert "🧩" in guide.locator("summary").inner_text()
        assert not guide.evaluate("el => el.open")
        for expected in [True, False, True]:
            guide.locator("summary").click()
            assert guide.evaluate("el => el.open") == expected
        guide.locator("a").click()
        page.wait_for_url("**#power-stacking")
        page.wait_for_selector("#main .stack-simple-rule")
        assert "Dáin" in page.locator("#main").inner_text()
        page.locator('#sideNav a[href="#patch-994"]' if width > 1050 else '.patch980-banner a').first.click()
        page.wait_for_selector("#filter994")
        assert page.locator("[data-version]").count() == 9
        for query, minimum in [("Drogoth", 3), ("xxxxzzzz", 0), ("", 53)]:
            page.fill("#filter994", query)
            count = page.locator("[data-version] li:visible").count()
            assert count >= minimum if minimum else count == 0
        total = page.evaluate("""() => {
            const paths = new Set(['home','power-stacking','calculator','compare','combat-simulator',
                'patch-994','patch-980','powers','debuffs','buildings','quality','creeps','summons',
                'inn','weapons','modifier-math','ring-heroes','ring-heroes/sauron','ring-heroes/galadriel','armor/SauronArmor','armor-types']);
            document.querySelectorAll('#updates994 a').forEach(a => paths.add(a.hash.slice(1)));
            const lists = {faction:DB.factions, entity:DB.entities, building:DB.building_catalog,
                spellpower:DB.spellbook_powers, creep:DB.creep_catalog, summon:DB.summon_catalog};
            for (const [prefix, list] of Object.entries(lists)) {
                for (const x of list) paths.add(prefix+'/'+(x.entity_id || x.id || x.slug));
            }
            for (const path of paths) {
                history.replaceState(null, '', '#'+path);
                render();
                if (path.startsWith('entity/')) {
                    const el = main.querySelector('.stat.recruitment');
                    const label = lang === 'fr' ? 'Temps de recrutement' : 'Recruitment time';
                    const lower = main.querySelector('.feedback-recruit strong');
                    const seconds = entityById(path.slice(7)).build_time_s;
                    const value = seconds == null ? '—' : fmt(seconds)+' s';
                    if (!el || !el.querySelector('small').textContent.includes(label)
                        || el.querySelector('strong').textContent !== value
                        || lower?.textContent !== value) throw Error('Recruitment '+path);
                }
                if (!main.innerText.trim() || main.innerText.includes('NaN')) throw Error(path);
                for (const img of main.querySelectorAll('img')) {
                    if (img.src.startsWith('file:')) throw Error(path+' '+img.src);
                }
                if (['home','patch-994','power-stacking','entity/AngmarWolfRiders','building/AngmarLumberMill'].includes(path)
                    && document.documentElement.scrollWidth > innerWidth+2) throw Error('Overflow '+path);
            }
            return paths.size;
        }""")
        print(language, width, total, "routes rendered")
    browser.close()
assert not errors, errors
