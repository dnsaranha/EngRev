package br.com.engrev.unitvrebuild

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.LiveTv
import androidx.compose.material.icons.filled.Movie
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.VideoLibrary
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.navigation.NavType
import androidx.navigation.compose.*
import androidx.navigation.navArgument

private data class MediaItem(
    val id: String,
    val title: String,
    val category: String,
    val description: String
)

private val demoCatalog = listOf(
    MediaItem("demo-1", "Conteúdo de demonstração 01", "Filme", "Item ilustrativo. Adicione apenas conteúdos próprios ou licenciados."),
    MediaItem("demo-2", "Conteúdo de demonstração 02", "Série", "Item ilustrativo para validar navegação e detalhes."),
    MediaItem("demo-3", "Canal de demonstração", "Ao vivo", "Nenhuma transmissão está configurada neste projeto.")
)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { RebuildApp() }
    }
}

@Composable
private fun RebuildApp() {
    val nav = rememberNavController()
    val entries = listOf(
        Triple("home", "Início", Icons.Default.Home),
        Triple("live", "Ao vivo", Icons.Default.LiveTv),
        Triple("movies", "Filmes", Icons.Default.Movie),
        Triple("series", "Séries", Icons.Default.VideoLibrary),
        Triple("list", "Minha lista", Icons.Default.Search)
    )
    val backStack by nav.currentBackStackEntryAsState()
    val route = backStack?.destination?.route ?: "home"

    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = Color(0xFF62D6C8),
            background = Color(0xFF0B1018),
            surface = Color(0xFF151D29)
        )
    ) {
        Scaffold(
            containerColor = MaterialTheme.colorScheme.background,
            bottomBar = {
                NavigationBar(containerColor = MaterialTheme.colorScheme.surface) {
                    entries.forEach { (key, label, icon) ->
                        NavigationBarItem(
                            selected = route == key,
                            onClick = { nav.navigate(key) { launchSingleTop = true; popUpTo("home") } },
                            icon = { Icon(icon, contentDescription = label) },
                            label = { Text(label) }
                        )
                    }
                }
            }
        ) { padding ->
            NavHost(navController = nav, startDestination = "home", modifier = Modifier.padding(padding)) {
                composable("home") { CatalogScreen("Destaques", demoCatalog, onOpen = { nav.navigate("detail/${it.id}") }) }
                composable("live") { CatalogScreen("Ao vivo", demoCatalog.filter { it.category == "Ao vivo" }, onOpen = { nav.navigate("detail/${it.id}") }) }
                composable("movies") { CatalogScreen("Filmes", demoCatalog.filter { it.category == "Filme" }, onOpen = { nav.navigate("detail/${it.id}") }) }
                composable("series") { CatalogScreen("Séries", demoCatalog.filter { it.category == "Série" }, onOpen = { nav.navigate("detail/${it.id}") }) }
                composable("list") { CatalogScreen("Minha lista", emptyList(), onOpen = {}) }
                composable("detail/{id}", arguments = listOf(navArgument("id") { type = NavType.StringType })) { entry ->
                    val item = demoCatalog.firstOrNull { it.id == entry.arguments?.getString("id") }
                    DetailScreen(item, onPlay = { nav.navigate("player/${item?.id ?: ""}") })
                }
                composable("player/{id}") { PlayerScreen() }
            }
        }
    }
}

@Composable
private fun CatalogScreen(title: String, items: List<MediaItem>, onOpen: (MediaItem) -> Unit) {
    var query by remember { mutableStateOf("") }
    val filtered = items.filter { it.title.contains(query, ignoreCase = true) }
    Column(Modifier.fillMaxSize().padding(horizontal = 18.dp)) {
        Spacer(Modifier.height(24.dp))
        Text("CATÁLOGO DE MÍDIA", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelLarge)
        Text(title, style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(16.dp))
        OutlinedTextField(
            value = query, onValueChange = { query = it }, modifier = Modifier.fillMaxWidth(),
            placeholder = { Text("Buscar no catálogo") }, leadingIcon = { Icon(Icons.Default.Search, null) },
            singleLine = true
        )
        Spacer(Modifier.height(16.dp))
        Text("Dados demonstrativos — conecte uma fonte autorizada para exibir conteúdo real.",
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary)
        Spacer(Modifier.height(12.dp))
        if (filtered.isEmpty()) {
            Text(if (items.isEmpty()) "Sua lista está vazia." else "Nenhum resultado encontrado.", modifier = Modifier.padding(12.dp))
        } else {
            LazyColumn(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                items(filtered, key = { it.id }) { item ->
                    Card(
                        modifier = Modifier.fillMaxWidth().clickable { onOpen(item) },
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
                    ) {
                        Column(Modifier.padding(16.dp)) {
                            Text(item.category.uppercase(), color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall)
                            Text(item.title, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.SemiBold)
                            Text(item.description, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun DetailScreen(item: MediaItem?, onPlay: () -> Unit) {
    Column(Modifier.fillMaxSize().padding(22.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        Text(item?.category ?: "Detalhes", color = MaterialTheme.colorScheme.primary)
        Text(item?.title ?: "Conteúdo indisponível", style = MaterialTheme.typography.headlineMedium)
        Text(item?.description ?: "O item solicitado não existe no catálogo demonstrativo.")
        Button(onClick = onPlay, enabled = item != null) { Text("Abrir player") }
    }
}

@Composable
private fun PlayerScreen() {
    Column(
        Modifier.fillMaxSize().padding(24.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text("PLAYER", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelLarge)
        Spacer(Modifier.height(12.dp))
        Text("Nenhuma mídia configurada", style = MaterialTheme.typography.titleLarge)
        Text("A reprodução será habilitada após integrar uma origem própria ou licenciada.",
            color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
