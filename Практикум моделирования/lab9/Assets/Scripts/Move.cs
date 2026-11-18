using UnityEngine;

public class Move : MonoBehaviour
{
    public float speed = 5.0f;

    // Update is called once per frame
    void Update()
    {

        Vector3 input = new Vector3(Input.GetAxis("Horizontal"), 0,
        Input.GetAxis("Vertical"));
        this.transform.Translate(input * speed * Time.deltaTime);
    }
}
