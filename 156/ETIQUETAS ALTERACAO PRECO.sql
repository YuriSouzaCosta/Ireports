select * from (
select codprod , descrprod, referencia ,SNK_GET_PRECO((select max(nutab) nutab from tgftab
where rownum = 1
) - 1,codprod, sysdate - 1) as preco_atual ,SNK_GET_PRECO((select max(nutab) nutab from tgftab
where rownum = 1
) - 2,codprod, sysdate - 2) as preco_anteriro  from tgfpro
where ativo = 'S'
and codprod in (select codprod from tgfest
where codemp in (1,3))
) where preco_atual <> preco_anteriro

