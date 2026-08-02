import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import Assunto, Prova, Questao, ProgressoSimulado

@login_required
def painel_estudo(request):
    assuntos = Assunto.objects.all()
    bancas = Prova.objects.values_list('banca', flat=True).distinct()
    return render(request, 'questoes/painel.html', {
        'assuntos': assuntos, 
        'bancas': bancas
    })

@login_required
def meus_simulados(request):
    simulados = ProgressoSimulado.objects.filter(usuario=request.user).order_by('-criado_em')
    
    lista_dados = []
    for sim in simulados:
        total = json.loads(sim.lista_ids_json)
        total_q = len(total)
        respondidas = sim.acertos + sim.erros_cont
        porcentagem = round((respondidas / total_q * 100), 1) if total_q > 0 else 0
        
        lista_dados.append({
            'obj': sim,
            'total_q': total_q,
            'respondidas': respondidas,
            'porcentagem': porcentagem
        })
        
    return render(request, 'questoes/meus_simulados.html', {'simulados': lista_dados})

@login_required
def criar_simulado(request):
    if request.method == 'POST':
        assunto_id = request.POST.get('assunto')
        banca = request.POST.get('banca')
        
        questoes = Questao.objects.all()
        nome_assunto = "Geral"
        nome_banca = banca if banca and banca != 'Todas' else "Todas as Bancas"
        
        if assunto_id and assunto_id != 'Todos':
            assunto_obj = Assunto.objects.filter(id=assunto_id).first()
            if assunto_obj:
                nome_assunto = assunto_obj.nome
            questoes = questoes.filter(prova__assunto_id=assunto_id)
            
        if banca and banca != 'Todas':
            questoes = questoes.filter(prova__banca=banca)
            
        lista_ids = list(questoes.values_list('id', flat=True))
        
        if not lista_ids:
            return redirect('painel_estudo')
            
        titulo = f"Assunto: {nome_assunto} | Banca: {nome_banca}"
        
        novo_simulado = ProgressoSimulado.objects.create(
            usuario=request.user,
            titulo_simulado=titulo,
            lista_ids_json=json.dumps(lista_ids),
            indice_atual=0,
            historico_ids_json=json.dumps([]),
            ids_erros_json=json.dumps([]),
            acertos=0,
            erros_cont=0
        )
        
        request.session['simulado_ativo_id'] = novo_simulado.id
        return redirect('responder_questao')
        
    return redirect('painel_estudo')

@login_required
def carregar_simulado(request, simulado_id):
    simulado = get_object_or_404(ProgressoSimulado, id=simulado_id, usuario=request.user)
    request.session['simulado_ativo_id'] = simulado.id
    return redirect('responder_questao')

@login_required
def excluir_simulado(request, simulado_id):
    simulado = get_object_or_404(ProgressoSimulado, id=simulado_id, usuario=request.user)
    if request.session.get('simulado_ativo_id') == simulado_id:
        request.session.pop('simulado_ativo_id', None)
    simulado.delete()
    return redirect('meus_simulados')

@login_required
@csrf_exempt
def responder_questao(request):
    simulado_id = request.session.get('simulado_ativo_id')
    if not simulado_id:
        return redirect('meus_simulados')
        
    progresso = get_object_or_404(ProgressoSimulado, id=simulado_id, usuario=request.user)
    
    lista_ids = json.loads(progresso.lista_ids_json)
    indice = progresso.indice_atual
    
    if not lista_ids or indice >= len(lista_ids):
        return redirect('resultado_simulado')
        
    questao_id = lista_ids[indice]
    questao = get_object_or_404(Questao, id=questao_id)
    
    historico = json.loads(progresso.historico_ids_json)
    if not historico or historico[-1] != questao_id:
        historico.append(questao_id)
        progresso.historico_ids_json = json.dumps(historico)
        progresso.save()

    progresso_str = f"{indice + 1} de {len(lista_ids)}"
    
    contexto = {
        'questao': questao,
        'progresso': progresso_str,
        'respondido': False,
        'simulado_titulo': progresso.titulo_simulado
    }
    
    if request.method == 'POST':
        escolha = request.POST.get('alternativa')
        if not escolha:
            contexto['erro'] = 'Por favor, selecione uma alternativa.'
            return render(request, 'questoes/responder.html', contexto)
            
        escolha_limpa = escolha.strip().capitalize()
        gabarito_limpo = questao.gabarito.strip().capitalize()
        
        if questao.alternativa_c:
            acertou = (escolha_limpa.upper() == gabarito_limpo.upper())
        else:
            norm_escolha = 'Certo' if escolha_limpa in ['Certo', 'Certa'] else 'Errado'
            norm_gabarito = 'Certo' if gabarito_limpo in ['Certo', 'Certa'] else 'Errado'
            acertou = (norm_escolha == norm_gabarito)
            
        ids_erros = json.loads(progresso.ids_erros_json)
        if acertou:
            progresso.acertos += 1
        else:
            progresso.erros_cont += 1
            if questao_id not in ids_erros:
                ids_erros.append(questao_id)
                progresso.ids_erros_json = json.dumps(ids_erros)
                
        progresso.save()
                
        contexto.update({
            'respondido': True,
            'acertou': acertou,
            'escolha': escolha
        })
        return render(request, 'questoes/responder.html', contexto)
        
    return render(request, 'questoes/responder.html', contexto)

@login_required
def questao_anterior(request):
    simulado_id = request.session.get('simulado_ativo_id')
    if not simulado_id:
        return redirect('meus_simulados')
        
    progresso = get_object_or_404(ProgressoSimulado, id=simulado_id, usuario=request.user)
    historico = json.loads(progresso.historico_ids_json)
    lista_ids = json.loads(progresso.lista_ids_json)
    
    if len(historico) > 1:
        historico.pop()
        anterior_id = historico[-1]
        progresso.historico_ids_json = json.dumps(historico)
        
        if anterior_id in lista_ids:
            progresso.indice_atual = lista_ids.index(anterior_id)
            progresso.save()
            
    return redirect('responder_questao')

@login_required
def proxima_questao(request):
    simulado_id = request.session.get('simulado_ativo_id')
    if simulado_id:
        progresso = ProgressoSimulado.objects.filter(id=simulado_id, usuario=request.user).first()
        if progresso:
            progresso.indice_atual += 1
            progresso.save()
    return redirect('responder_questao')

@login_required
def resultado_simulado(request):
    simulado_id = request.session.get('simulado_ativo_id')
    if not simulado_id:
        return redirect('meus_simulados')
        
    progresso = get_object_or_404(ProgressoSimulado, id=simulado_id, usuario=request.user)
    total = progresso.acertos + progresso.erros_cont
    porcentagem = round((progresso.acertos / total * 100), 1) if total > 0 else 0
    
    return render(request, 'questoes/resultado.html', {
        'acertos': progresso.acertos,
        'erros': progresso.erros_cont,
        'porcentagem': porcentagem
    })

def registrar_usuario(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('painel_estudo')
    else:
        form = UserCreationForm()
    return render(request, 'questoes/registrar.html', {'form': form})