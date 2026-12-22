// Diz ao Windows que a janela da Claudete (feita pelo Edge) e da Claudete: icone, nome e o que abrir quando ela esta fixada
// na barra de tarefas. Quem usa e o icone-barra.ps1. So C# 5 (o compilador do PowerShell que vem no Windows) e sem acentos.
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;

public static class BarraClaudete
{
    [StructLayout(LayoutKind.Sequential, Pack = 4)]
    struct Chave { public Guid Grupo; public uint Numero; public Chave(uint n) { Grupo = new Guid("9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3"); Numero = n; } }

    [StructLayout(LayoutKind.Sequential)]
    struct Valor { public ushort Tipo; public ushort r1; public ushort r2; public ushort r3; public IntPtr Texto; public IntPtr r4; }

    [ComImport, Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IPropriedades
    {
        void GetCount(out uint n);
        void GetAt(uint i, out Chave c);
        void GetValue(ref Chave c, out Valor v);
        void SetValue(ref Chave c, ref Valor v);
        void Commit();
    }

    [DllImport("shell32.dll", PreserveSig = false)]
    static extern void SHGetPropertyStoreForWindow(IntPtr janela, ref Guid iid, [MarshalAs(UnmanagedType.Interface)] out IPropriedades p);
    [DllImport("shell32.dll", CharSet = CharSet.Unicode, PreserveSig = false)]
    static extern void SHGetPropertyStoreFromParsingName(string arquivo, IntPtr contexto, int modo, ref Guid iid, [MarshalAs(UnmanagedType.Interface)] out IPropriedades p);
    [DllImport("ole32.dll")]
    static extern int PropVariantClear(ref Valor v);

    delegate bool Visita(IntPtr janela, IntPtr extra);
    [DllImport("user32.dll")] static extern bool EnumWindows(Visita v, IntPtr extra);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr janela);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr janela, StringBuilder t, int max);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr janela, StringBuilder t, int max);

    // numeros das propriedades (propkey.h): 2 = comando, 3 = icone, 4 = nome, 5 = identidade
    static string Ler(IPropriedades p, uint numero)
    {
        Chave c = new Chave(numero); Valor v;
        p.GetValue(ref c, out v);
        string t = v.Tipo == 31 ? Marshal.PtrToStringUni(v.Texto) : null;
        PropVariantClear(ref v);
        return t;
    }

    static void Gravar(IPropriedades p, uint numero, string texto)
    {
        Chave c = new Chave(numero);
        Valor v = new Valor(); v.Tipo = 31; v.Texto = Marshal.StringToCoTaskMemUni(texto);
        try { p.SetValue(ref c, ref v); } finally { PropVariantClear(ref v); }
    }

    // a janela propria tem o titulo so "Claudete"; numa aba comum do Edge o titulo termina com o nome do navegador
    static List<IntPtr> Janelas(string titulo)
    {
        List<IntPtr> achadas = new List<IntPtr>();
        EnumWindows(delegate(IntPtr j, IntPtr x)
        {
            if (!IsWindowVisible(j)) return true;
            StringBuilder t = new StringBuilder(300), k = new StringBuilder(100);
            GetWindowText(j, t, 300); GetClassName(j, k, 100);
            if (t.ToString() == titulo && k.ToString().StartsWith("Chrome_WidgetWin")) achadas.Add(j);
            return true;
        }, IntPtr.Zero);
        return achadas;
    }

    // devolve quantas janelas da Claudete existem agora (todas ficam marcadas)
    public static int MarcarJanelas(string titulo, string id, string comando, string icone)
    {
        List<IntPtr> janelas = Janelas(titulo);
        foreach (IntPtr j in janelas)
        {
            Guid iid = typeof(IPropriedades).GUID; IPropriedades p;
            SHGetPropertyStoreForWindow(j, ref iid, out p);
            try
            {
                if (Ler(p, 5) == id && Ler(p, 2) == comando && Ler(p, 3) == icone) continue;
                Gravar(p, 2, comando); Gravar(p, 3, icone); Gravar(p, 4, titulo);
                Gravar(p, 5, id); // a identidade por ultimo: e ela que faz a barra reler o resto
                p.Commit();
            }
            finally { Marshal.ReleaseComObject(p); }
        }
        return janelas.Count;
    }

    // o atalho com a mesma identidade: janela aberta e icone fixado viram um botao so
    public static void MarcarAtalho(string arquivo, string id)
    {
        Guid iid = typeof(IPropriedades).GUID; IPropriedades p;
        SHGetPropertyStoreFromParsingName(arquivo, IntPtr.Zero, 2, ref iid, out p); // 2 = ler e gravar
        try { if (Ler(p, 5) != id) { Gravar(p, 5, id); p.Commit(); } }
        finally { Marshal.ReleaseComObject(p); }
    }
}
