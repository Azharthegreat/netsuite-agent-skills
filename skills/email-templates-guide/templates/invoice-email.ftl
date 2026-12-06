<#-- Invoice email, scriptable template. Variable names (transaction, entity) are the usual ones for
     transaction emails but must be confirmed with a test merge in your account. -->
<p>
<#if entity.firstName?has_content>Hello ${entity.firstName},<#else>Hello,</#if>
</p>

<p>Invoice ${transaction.tranid} is attached<#if transaction.duedate?has_content>, due ${transaction.duedate}</#if>.</p>

<#if (transaction.item?size > 0)>
<table>
  <#list transaction.item as line>
  <tr>
    <td>${line.item}</td>
    <td>${line.quantity}</td>
    <td>${line.amount}</td>
  </tr>
  </#list>
</table>
</#if>

<#-- FreeMarker inside an HTML attribute needs the FM markers -->
<#--FM:BEGIN--><p style="color: <#if (transaction.amountremaining > 0)>#b00020<#else>#1b5e20</#if>">Balance: ${transaction.amountremaining}</p><#--FM:END-->

${preferences.message_signature}
