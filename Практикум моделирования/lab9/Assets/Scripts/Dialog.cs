using System.Collections;
using System.Collections.Generic;
using UnityEngine;
public class Dialog : MonoBehaviour
{
    // Метод-функция, вызываемая при столкновении объектов
    void OnCollisionEnter(Collision myCollision)
    {
        // Определение столкновения с двумя разноименными объектами
        // Обращаемся к имени объекта, с которым столкнулись
        Debug.Log("Hit with " + myCollision.gameObject.name);

        // Уничтожаем объект, с которым столкнулся наш куб
        Destroy(myCollision.gameObject);
    }
}
